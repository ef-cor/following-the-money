---
status: accepted
date: 2026-12-05
proposer: author
topic: project
---
# 0026: A model that predicts the flow of money is at the heart of the project

- Decided by: author

## Context

Decision 0002 (merged into this record, under Alternatives) made the AI-first codebase the main demonstration and the predictive model optional. The author has now put the model at the centre: "our project does have a working idea and model at the heart of it, which is build a model that predicts the flow of the money based on real world conditions, liquidity distribution etc. If the AI first approach gets rejected, the model still survives."

## Decision

The heart of the project is a model that predicts the flow of money between the asset classes from real-world conditions, such as the amount of liquidity and how it is distributed. The AI-first way of building it is still part of the case study, but the project no longer depends on that being accepted as its main contribution.

What the model predicts is settled in [0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md): which asset classes are expected to do well, and where the money should flow. Its inputs, horizon and test are open question 12.

## Alternatives and why they were dropped

- **Decision 0002 as it was: the AI-first codebase as the main contribution, the model optional (was 0002).** Dropped by the author: if the AI-first approach is not accepted, the project needs a model to stand on. 0002 had chosen it because the author valued the engineering practice more than model results, and because the assessment rewards reasoned process and honest findings over the height of results. Under 0002 a predictive model was to be designed if the analysis suggested one, and built only if time allowed.

## Consequences

- Decision 0002 is superseded, and merged into this record.
- A machine learning model becomes a certain touchpoint with the lecture, not an optional one.
- Claude Code notes the project brief's known limits now apply to the model directly. There have been few liquidity cycles since 2008, so a model has few independent examples to learn from. And it has to be tested on data it was not fitted to, against a simple baseline.
- The role of the LLM-written briefing, which decision [0008](0008-briefing-writer-is-the-central-product.md) made "the central feature of the product", stays, and uses the model's predictions ([0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md)).

Updated on 2026-12-05: [0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md) settled what the model predicts and what the briefing does with it. On 2026-12-06, record 0002 was merged into this one ([0033](0033-how-decisions-are-recorded.md)). Also on 2026-12-06, [0042](0042-the-case-study-has-two-tiers-the-way-of-building-with-ai-first-the-liquidity-model-second.md) set the case study in two tiers: the way of building with AI tools comes first, and the model is the heart of the second tier, no longer of the project as a whole.
