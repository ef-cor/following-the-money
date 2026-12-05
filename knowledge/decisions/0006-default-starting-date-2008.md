---
status: accepted
date: 2026-12-05
proposer: author
topic: analysis
---
# 0006: The default starting date is 2008

- Decided by: author

## Context

The analysis follows liquidity and asset values forward from a starting date. The date is a parameter, but one default is needed for the main results.

## Decision

The default starting point is 2008, the start of large-scale central bank asset purchases. The exact day is set when the data series are checked.

## Alternatives and why they were dropped

- **2020 (pandemic stimulus).** Not chosen as the default because the period since then contains a single expansion and contraction of liquidity. Starting in 2008 covers several, which gives any pattern more examples to rest on. 2020 remains available as a second run because the date is a parameter.

## Consequences

- Every series used must reach back to 2008 or be marked as joining later. Bitcoin did not exist at the start of 2008, so it joins when reliable price data begins (see decision [0007](0007-six-asset-classes.md)).
