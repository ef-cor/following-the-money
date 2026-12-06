---
status: accepted
date: 2026-12-06
proposer: Claude Code
topic: analysis
---
# 0040: The source of growth is measured as each asset class against the money supply

- Decided by: Claude Code proposed the method in open question 4 on 2026-12-05. The author answered on the attention page on 2026-12-06: "Yes the proposal makes sense." The author accepted the record in the chat on 2026-12-06.

## Context

Step 3 of the [project brief](../project-brief.md) asks how much of each asset class's growth since 2008 came from money creation ("money printing") and how much from investors moving into it. Price and money data alone do not say which is which, so a method had to be chosen (open question 4).

## Decision

Each asset class is expressed as a ratio to the money supply, both indexed to 100 at the starting date.

- Growth at a constant ratio is attributed to money creation: the asset class grew as fast as the money did.
- A change in the ratio is the remainder: the part of the growth that money creation does not account for.
- The remainder is compared with investor flow data for the classes where such data is freely available.

## Alternatives and why they were dropped

The reasons are Claude Code's.

- **A regression of each class's growth on the growth of money, with the residual as the remainder.** It needs a fitted coefficient per class, and that coefficient would itself have to be explained. With few liquidity cycles since 2008, the coefficient would rest on few examples. A ratio needs no fitting and can be read off a chart.
- **Splitting market value into price and quantity**, that is, new issuance against price rises. It needs the market value of every class over time. The free series of [0034](0034-free-monthly-data-for-the-assets-and-liquidity-not-committed.md) are prices and indexes, not market values.
- **Investor flow data alone.** It measures "more people investing" directly. But it was not known that such data is freely available for all six classes back to 2008, so it can serve only as a comparison where it exists.

## Consequences

- Step 3 builds on the growth figures of step 2, the next piece of work after the briefing writer.
- The remainder is not proof that investors moved in. It is everything the money supply does not account for: earnings, interest rates, valuation and investor flows together. The analysis has to say so.
- Two details are settled when the step is built:
  - which money measure to use, US M2 or the three central banks' total from [0034](0034-free-monthly-data-for-the-assets-and-liquidity-not-committed.md);
  - which flow data is free to use, registered with the `add-source` skill first.
- The ratio compares prices with money, not market values with money. Equities and bonds are total returns, which include dividends and interest; the other four classes are prices only, so their ratios are not like for like.

Updated on 2026-12-07: equities and bonds are total returns, not price series, as the analysis reviewer found; the briefing uses US M2 as the money measure for now (one line in [minor-decisions.md](minor-decisions.md)).
