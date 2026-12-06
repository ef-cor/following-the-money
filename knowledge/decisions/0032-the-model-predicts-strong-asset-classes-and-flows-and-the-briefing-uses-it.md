---
status: accepted
date: 2026-12-05
proposer: author
topic: analysis
---
# 0032: The model predicts which asset classes should do well and where the money should flow; the briefing uses its predictions

- Decided by: author, on the attention page, and confirmed in the chat. The options offered there and the list of what stays open are Claude Code's.

## Context

Decision [0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md) put a prediction model at the heart of the project and left open what it predicts ([open question 12](../open-questions.md)). Decision [0008](0008-briefing-writer-is-the-central-product.md) had made the LLM-written briefing the central feature of the product; with the model at the heart, the briefing's role was unclear. The attention page asked the author both questions. For the target it offered two options: which asset class does best relative to the others over the next month, or the share of new money going into each asset class.

## Decision

The author's answers:

- On the target: "A bit of both, which asset class is expected to do well based on historic trend and where should the money flow."
- On the briefing: "It is a bit of both. The LLM briefer will use the model as well. The model trains on the data, makes predictions. And LLM briefer uses this as part of its response."

So:

- **The model predicts two things:** which asset classes are expected to do well, learned from their historic trends, and where the money should flow between the asset classes.
- **The briefing stays as planned and also reports the model's predictions.** It still explains what happened and why (0008). The model is trained on the data and makes its predictions, and the briefing writer receives them together with the computed numbers.

Still open, in open question 12: the horizon of the predictions; the inputs besides the historic trends; how the model is tested; and whether "where the money should flow" means a forecast of where it will flow or a suggested allocation.

## Alternatives and why they were dropped

- **Only which asset class does best relative to the others.** Offered on the attention page. The author chose both targets.
- **Only the share of new money going into each asset class.** Offered on the attention page. The author chose both targets.
- **Drop the briefing.** Offered on the attention page. Not chosen: the author keeps it and has it use the model.
- **The briefing only explains the model's predictions.** Offered on the attention page. The author chose a mix of this and the briefing as first planned.

## Consequences

- The model has two outputs to build and test instead of one. Claude Code notes that both have to be tested on data the model was not fitted to and against a simple baseline, such as "last period's best asset class stays best", and that the project brief's limit of few independent liquidity cycles applies to both.
- "Based on historic trend" makes past returns an input, not only liquidity. Claude Code notes that a model of trends alone would not show what liquidity adds, so the test should compare the model with and without the liquidity inputs.
- The briefing writer's input now includes the predictions, so the briefing must report them correctly and never present a prediction as a fact. How its output is tested was settled later ([0041](0041-the-briefing-takes-its-causes-from-dated-central-bank-announcements-and-covers-each-refresh-and-the-whole-period.md)).
- Claude Code notes that a briefing saying where money "should" flow can read as investment advice, so it should say that it is the output of a model built for a course.
- Decisions 0008 and 0026, the project brief, the README and open question 12 now say this.

Updated on 2026-12-06: open question 11, on testing the briefing, was settled ([0041](0041-the-briefing-takes-its-causes-from-dated-central-bank-announcements-and-covers-each-refresh-and-the-whole-period.md) and one line in [minor-decisions.md](minor-decisions.md)).
