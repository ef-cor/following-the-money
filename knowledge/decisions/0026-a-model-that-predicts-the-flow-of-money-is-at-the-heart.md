---
status: accepted
date: 2026-12-05
proposer: author
topic: project
---
# 0026: A model that predicts the flow of money is at the heart of the project

- Decided by: author

## Context

Decision [0002](0002-ai-first-codebase-is-the-demonstration.md) made the AI-first codebase the main demonstration and the predictive model optional. The author has now put the model at the centre: "our project does have a working idea and model at the heart of it, which is build a model that predicts the flow of the money based on real world conditions, liquidity distribution etc. If the AI first approach gets rejected, the model still survives."

## Decision

The heart of the project is a model that predicts the flow of money between the asset classes from real-world conditions, such as the amount of liquidity and how it is distributed. The AI-first way of building it is still part of the case study, but the project no longer depends on that being accepted as its main contribution.

What exactly the model predicts, from which inputs, over what horizon and how it is tested is open question 12.

## Alternatives and why they were dropped

- **Decision [0002](0002-ai-first-codebase-is-the-demonstration.md) as it was: the AI-first codebase as the main contribution, the model optional.** Dropped by the author: if the AI-first approach is not accepted, the project needs a model to stand on.

## Consequences

- Decision [0002](0002-ai-first-codebase-is-the-demonstration.md) is superseded.
- A machine learning model becomes a certain touchpoint with the lecture, not an optional one.
- Claude Code notes the project brief's known limits now apply to the model directly. There have been few liquidity cycles since 2008, so a model has few independent examples to learn from. And it has to be tested on data it was not fitted to, against a simple baseline.
- The role of the LLM-written briefing, which decision [0008](0008-briefing-writer-is-the-central-product.md) made "the central feature of the product", is now unclear. It is on the attention list.
