---
status: accepted
date: 2026-12-05
proposer: author
topic: project
---
# 0001: Topic is global liquidity and asset rotation, not daily stock forecasting

- Decided by: author

## Context

The original outline (`docs/Case Study Outline Stock Forecasting and Paper Trading.docx`) proposed forecasting next-day returns of stock indices with a pretrained time-series model, adding a market graph and news sentiment, and paper trading on the forecasts. It was never submitted as an exposé. The author was no longer convinced by it and wanted a simpler and more interesting question.

## Decision

The project tracks global liquidity and the value of the major asset classes from a chosen starting date, asks where the growth came from, and measures how the asset classes react to one another. See `knowledge/project-brief.md`.

## Alternatives and why they were dropped

- **Daily stock forecasting with paper trading (the original outline).** Dropped by the author as too complicated and less interesting. Claude Code's review added three practical problems: next-day returns are close to unpredictable, so the most likely result was a null; index closing times differ by time zone, which makes it easy to use information that was not yet available; and a few weeks of paper trades are too short a record to show anything.
- **Liquidity as an input to a forecasting model.** Considered as a way to keep forecasting central. Dropped because the author wants the question simple and the effort spent on the way of working; prediction stays as an optional last step (decision 0002, now in [0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md)).

## Consequences

- Data is weekly or monthly, not daily, so there is no time zone alignment problem and no broker account is needed.
- The history contains few independent liquidity cycles, so conclusions will be tentative. This has to be stated in the results.
