---
status: superseded by 0015
date: 2026-12-05
proposer: author
topic: process
---
# 0012: The author relies on briefs and independent verification, not on reading every line

- Decided by: author

## Context

A coding agent writes all the code in this project, and the amount already written exceeds what one person can read carefully. Decision [0005](0005-explain-back-before-code-is-kept.md) proposed that the author explain each module back before it is kept. The author rejected it.

## Decision

The author does not aim to read or explain every line. Their effort goes to three things: knowing why every decision was taken, knowing where their attention is needed, and knowing what they should know. To make that safe:

- every piece of work comes with a brief that says what is being done;
- how it is done is checked by another AI agent, not by the author;
- the result is a pipeline whose output can be verified without reading all of it.

Building this pipeline is one of the author's main interests in the project.

## Alternatives and why they were dropped

- **Explain-back before code is kept (decision [0005](0005-explain-back-before-code-is-kept.md)).** Rejected by the author: reading cannot keep up with the amount of code an agent produces, and the author's attention is better spent on decisions than on lines.
- **Read everything once at the end.** Dropped for the same reason, only later.
- **Rely on the writing agent's own account of its work.** Not acceptable under this decision, which asks for a second agent to check the work. Claude Code adds: the agent that wrote the code describes what it intended, so its account cannot reveal where the code differs from the intention.

## Consequences

- **This conflicts with a rule in the assessment.** `docs/Documentation_of_learnings.txt` says: "you must understand every line you hand in. Questions in the Q&A may address any part of the code, for example why a function exists, what a parameter does, or what happens if you change it. Code you cannot explain counts as not yours." Claude Code raised this; the decision does not resolve it. Two things reduce the risk. The exposé should state this approach openly so the lecturer can agree to it or object before the work is done (open question 8). And the briefs should answer exactly the three kinds of question the rule names: why a piece of code exists, what its parameters do, and what happens if they change.
- The checking agent is the same kind of model as the writing agent and may share its blind spots. The pipeline therefore also needs checks that do not depend on a model's judgement: tests, type checks, data checks.
- `CLAUDE.md` no longer tells the agent that the author will read every line. It still asks for small, plain code, because that is also easier for a second agent to check and for the author to answer questions about.
- The concrete form of the pipeline is proposed in decision 0013.
