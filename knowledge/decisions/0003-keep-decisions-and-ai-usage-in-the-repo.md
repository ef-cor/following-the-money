---
status: accepted
date: 2026-12-05
proposer: author
topic: process
---
# 0003: Keep decision records and the AI usage log in the repo from the first day

- Decided by: author

## Context

The documentation must give a reason for every non-obvious choice, describe what went wrong, and declare all AI use. Undeclared AI use counts as a violation of the declaration of authorship.

## Decision

Every decision gets a short numbered record in `knowledge/decisions/` at the time it is made. Every working session with an AI tool gets a row in `knowledge/ai-usage.md`. The coding agent is instructed to maintain both (see `CLAUDE.md`).

## Alternatives and why they were dropped

- **Reconstruct the reasons when writing the documentation.** Dropped because reasons and failed attempts are forgotten within weeks, and a reconstructed account is less honest than a contemporaneous one.
- **Rely on git commit messages.** Dropped because commits record what changed, not which alternatives were considered and rejected.

## Consequences

- The three-page documentation can be written largely from these files.
- The agent also reads the records, so a settled decision is not reopened in a later session.
