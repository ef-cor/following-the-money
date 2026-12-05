---
status: accepted
date: 2026-12-05
proposer: author
topic: analysis
---
# 0007: Six asset classes are tracked

- Decided by: author

## Context

The project compares how asset classes grow and react to one another. The set has to be small enough to explain and wide enough to show rotation between different kinds of asset.

## Decision

The project tracks global equities, government bonds, gold, Bitcoin, commodities and real estate.

## Alternatives and why they were dropped

- **Individual stocks or sectors.** Dropped because the question is about money moving between kinds of asset, not within one.
- **A longer list (corporate bonds, currencies, private assets).** Dropped to keep the comparison readable; six classes already give fifteen pairs.

## Consequences

- How each class is measured (index level, total market value, a fund that tracks it) is still open; see open question 2.
- Bitcoin has no data for the first years after the 2008 starting date. It enters the comparison when its series begins, and results that include it cover a shorter period.
- Real estate is priced monthly or quarterly, more slowly than the others. The common frequency of the analysis has to allow for that.
