---
status: rejected
date: 2026-12-05
proposer: Claude Code
topic: process
---
# 0005: The author explains each module back before it is kept

- Decided by: proposed by Claude Code; rejected by the author on 2026-12-05

## Outcome

Rejected. Decision [0012](0012-briefs-and-independent-verification-not-line-by-line-reading.md) records what the author chose in its place; the author later softened that in decision [0015](0015-the-author-reads-the-code-with-briefs-as-a-guide.md), which is the one in force.

The author's reason: all the code will be written by AI, and the amount already written exceeds what a person can read. Understanding the code still matters, but the author is more concerned with building a pipeline whose output can be verified. Briefs should say what is being done; how it is done is checked by another AI agent. What the author needs, for themselves and for the presentation, is to know why every decision was taken, where their attention is needed and what they should know. Knowing every line does not make sense.

The assessment rule that this proposal was written for is unchanged; decision [0012](0012-briefs-and-independent-verification-not-line-by-line-reading.md) deals with that conflict.

## Context

The assessment states that the author must understand every line handed in and that code they cannot explain counts as not theirs. When a coding agent writes most of the code, it is easy to accept code that works without understanding it.

## Decision

When the agent finishes a module, it writes a short walkthrough of what each function does and why it exists. The author reads the code against the walkthrough and keeps the module only once they can explain it without the walkthrough. Anything they cannot explain is simplified or removed.

## Alternatives and why they were dropped

- **Review everything once at the end.** Dropped because the amount of unread code grows faster than it can be reviewed, and misunderstandings found late are expensive to fix.
- **Have the author write all code by hand.** Dropped because it defeats the purpose of the project (decision [0002](0002-ai-first-codebase-is-the-demonstration.md)).

## Consequences

- Progress is slower per module.
- The codebase stays small and plain, since anything hard to explain gets cut.
