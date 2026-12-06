---
status: accepted
date: 2026-12-06
proposer: author
topic: project
---
# 0042: The case study has two tiers: how a codebase is built with AI tools first, the liquidity model second

- Decided by: the author, in the chat on 2026-12-06, after reading Claude Code's first draft of the documentation of learnings and rewriting its topic and question. The wording of this record is Claude Code's.

## Context

[0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md) put the prediction model at the heart of the project and left the AI-first way of building as "still part of the case study". Claude Code wrote the first draft of the documentation on that reading: the topic was liquidity and the asset classes, and the time spent on roles, pages and records appeared as the biggest problem, "process took the time the product needed".

The author rewrote the draft's topic and question and said: "this should tell you that there is a gap between what I am trying to do and what this doc is about. This is why I have spent more time on the process then on the central question. My project is two tiered, firstly how a codebase is built and problems solved with AI tools now and then second, the actual problem."

## Decision

The case study has two tiers, and each has its own question.

- **Tier 1, the way of building.** How a codebase, its tools and its rules are set up so that AI tools can work on a hard problem: the standing instructions, the knowledge repository, the automatic checks, the reviewer agents, the four roles and their pages ([0009](0009-scaffold-ai-tooling-up-front.md), [0028](0028-reviews-run-on-results-and-once-at-the-end.md), [0036](0036-work-moves-through-four-roles-and-the-author-routes-every-step.md)). This tier comes first.
- **Tier 2, the problem.** The model that predicts which asset class does best from trend and liquidity ([0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md), [0035](0035-the-core-model-ridge-per-asset-on-trend-and-liquidity-tested-walk-forward.md)). It is the hard problem the way of building is tried on, and it stays the heart of this tier.

The documentation of learnings and the presentation are written on this reading. The time spent on the first tier is reported as the first tier's work, with what it found, not as time lost.

## Alternatives and why they were dropped

- **[0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md) read alone: the model is the subject, and the way of building is background.** Dropped by the author: it does not describe what the author set out to do, and it makes most of the project's work look like a detour.
- **The earlier decision 0002, merged into [0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md): the AI-first codebase is the main demonstration and the model is optional.** Not taken up again. The model is built and has two recorded experiments, and the author named it as the second tier. The author's reason in 0026 still holds: if the AI-first part is not accepted, the model stands. This reading of why 0002 was not revived is Claude Code's.
- **Two separate case studies.** Not considered by the author. Claude Code notes that the tiers depend on each other: the first tier's checks are judged by what they caught in the second tier's experiments.

## Consequences

- The documentation states both questions and reports findings for both. The lecture touchpoint of the first tier is LLM agents, assessed with the concepts of Part 1; that of the second is machine learning.
- The first tier needs evidence of its own, not only a description of the tooling: what the reviews and the Marquee found, what was dropped (briefs, a record for every choice) and why.
- What was not built in the second tier (the briefing writer, the descriptive analysis) is still reported plainly. The two tiers explain where the time went; they do not remove the gap.
- Claude Code notes a risk for the Q&A. The course says the author must be able to explain every line handed in, and the first tier's code is the larger part of the repository, so the walkthrough ([0027](0027-no-briefs-one-walkthrough-at-the-end.md)) has to cover `tools/` as well as the model.
