---
status: superseded by 0026
date: 2026-12-05
proposer: author
topic: project
---
# 0002: The AI-first codebase is the main demonstration; the predictive model is optional

- Decided by: author

## Context

The course grades the documentation of learnings (60 points) and a presentation (40 points). Most of the questions the documentation must answer are about process: which choices were made and why, what went wrong, what the author contributed. The author wants to learn and show how an AI engineer works.

## Decision

The main contribution of the case study is the way the codebase is built and run with a coding agent: standing instructions, a knowledge repo, decision records, automated checks and the rest of the tooling. The analysis question is kept simple on purpose. A predictive model is designed if the analysis suggests one, and built only if time allows.

## Alternatives and why they were dropped

- **Model results as the main contribution.** Dropped because the author values the engineering practice more, and because the assessment rewards reasoned process and honest findings over the height of results.

## Consequences

- The project still needs clear touchpoints with the lecture. With the model optional, the certain touchpoint is AI coding agents assessed with the Part 1 concepts. Whether that is enough should be confirmed with the lecturer (open question 8); an LLM component in the product would strengthen it (open question 5).
- An AI-first workflow raises the risk of handing in code the author cannot explain. Decision [0005](0005-explain-back-before-code-is-kept.md) addresses this.
