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

The product's central feature is a briefing writer: after each data refresh, an LLM receives the computed numbers and writes a short briefing that explains what happened and why. The analysis exists to feed it.

## Alternatives and why they were dropped

- **Dashboard of charts only.** Dropped because it leaves the interpretation to the reader and gives the project no LLM component of its own.
- **Briefing as an optional extra.** Dropped by the author in favour of making it the centre.

## Consequences

- The project gains a second certain lecture touchpoint (large language models used inside the product), in addition to AI coding agents.
- The briefing needs a versioned system prompt and a way to test its output.
- "What happened" can be checked against the numbers. "Why" cannot be read from price and liquidity data alone, and an LLM asked for a cause will supply a plausible one from memory whether or not it is true. The system therefore has to hand the model evidence for causes and the briefing has to separate what the evidence supports from what it does not. Where that evidence comes from is open question 9.
- This decision concerns the product. The AI-first codebase remains the main demonstration of the case study (decision [0002](0002-ai-first-codebase-is-the-demonstration.md)).
