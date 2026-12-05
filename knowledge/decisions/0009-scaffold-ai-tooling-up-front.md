---
status: accepted
date: 2026-12-05
proposer: author
topic: process
---
# 0009: Scaffold the AI tooling up front

- Decided by: author

## Context

Decision [0004](0004-add-ai-tooling-one-piece-at-a-time.md) proposed adding hooks, skills, subagents and automated checks one at a time as the work needed them. The author rejected it.

## Decision

The agent tooling is set up at the start of the project, before the analysis code: hooks, skills, subagents, permissions and continuous integration.

## Alternatives and why they were dropped

- **One piece at a time (decision [0004](0004-add-ai-tooling-one-piece-at-a-time.md)).** Rejected by the author. The tooling is the main demonstration of the case study (decision [0002](0002-ai-first-codebase-is-the-demonstration.md)), so it should exist and be in use from the first line of analysis code, not arrive piecemeal.

## Consequences

- Some tooling will exist before the problem it solves has occurred. Each piece still needs a stated purpose the author can give in the Q&A.
- Tooling that turns out to be unused should be removed, with a decision record saying why.
