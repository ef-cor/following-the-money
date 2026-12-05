# 0004: Add AI tooling one piece at a time, each with a decision record

- Date: 2026-12-05
- Status: rejected
- Decided by: proposed by Claude Code; rejected by the author on 2026-12-05

## Outcome

Rejected. The author wants the full tooling in place from the start. Decision 0009 records what was chosen.

## Context

The author wants the repository to use the full range of current AI-first practice: agent instructions, a knowledge repo, hooks, skills, subagents, automated checks, versioned prompts. The questions in the presentation's Q&A may address any part of what is handed in.

## Decision

Start with the minimum (agent instructions, knowledge repo, decision records, AI usage log). Add each further piece when the work first needs it, and write a decision record saying what problem it solves.

## Alternatives and why they were dropped

- **Scaffold everything up front.** Dropped because configuration that solves no problem yet cannot be explained beyond "it is best practice", and because the order in which the pieces became necessary is itself material for the documentation.

## Consequences

- The repository looks sparse at first.
- Each piece of tooling arrives with a reason the author can give in the Q&A.
