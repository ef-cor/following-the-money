---
status: accepted
date: 2026-12-05
proposer: author
topic: project
---
# 0008: An LLM-written briefing is the central feature of the product

- Decided by: author

## Context

The analysis produces numbers: liquidity levels, asset growth, relative moves. The author wants the product to explain them, not only display them. Until now an LLM component inside the product was an open question.

## Decision

The product's central feature is a briefing writer: after each data refresh, an LLM receives the computed numbers and writes a short briefing that explains what happened and why. The analysis and the prediction model's output feed it ([0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md)).

## Alternatives and why they were dropped

- **Dashboard of charts only.** Dropped because it leaves the interpretation to the reader and gives the project no LLM component of its own.
- **Briefing as an optional extra.** Dropped by the author in favour of making it the centre.

## Consequences

- The project gains a second certain lecture touchpoint (large language models used inside the product), in addition to AI coding agents.
- The briefing needs a versioned system prompt and a way to test its output.
- "What happened" can be checked against the numbers. "Why" cannot be read from price and liquidity data alone, and an LLM asked for a cause will supply a plausible one from memory whether or not it is true. The system therefore has to hand the model evidence for causes and the briefing has to separate what the evidence supports from what it does not. That evidence comes from dated central bank announcements ([0041](0041-the-briefing-takes-its-causes-from-dated-central-bank-announcements-and-covers-each-refresh-and-the-whole-period.md)).
- This decision concerns the product. At the heart of the project is the prediction model ([0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md)), and the briefing reports its predictions ([0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md)).

Updated on 2026-12-05: decision 0002 was superseded by, and is now merged into, [0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md), which put the prediction model at the heart of the project, and [0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md) has the briefing use the model's predictions. On 2026-12-06, [0041](0041-the-briefing-takes-its-causes-from-dated-central-bank-announcements-and-covers-each-refresh-and-the-whole-period.md) settled where the evidence for causes comes from, which this record had left open.
