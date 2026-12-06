---
status: accepted
date: 2026-12-05
proposer: Claude Code
topic: analysis
---
# 0034: Free monthly series for the six asset classes and for liquidity, downloaded on demand and not committed

- Decided by: proposed by Claude Code, to answer [open questions 2 and 3](../open-questions.md) so that the core model ([0035](0035-the-core-model-ridge-per-asset-on-trend-and-liquidity-tested-walk-forward.md)) can be built. Every source was checked on its provider's page on 2026-12-05 and is registered in [sources.md](../sources.md). Accepted by the author on 2026-12-06, after asking whether historic exchange rates are used (they are; see Liquidity).

## Context

The model ([0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md), [0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md)) needs a monthly return for each of the six asset classes ([0007](0007-six-asset-classes.md)) and a measure of liquidity and how it is distributed. Open question 2 asked how each asset class is measured, open question 3 which liquidity measure to use. The data has to be free and its terms of use known.

## Decision

**Asset classes**, one monthly return each, in US dollars:

| Asset class | Series | Source | How the monthly return is made |
|---|---|---|---|
| Global equities | Developed-markets market return (Mkt-RF plus RF) | Kenneth French Data Library | given as a monthly total return |
| Government bonds | 10-year US Treasury yield, `DGS10`, last day of the month | FRED (Federal Reserve) | approximated from the yield: last month's yield / 12 minus 8.5 × the change in yield |
| Gold | Gold price, monthly average | World Bank Pink Sheet | change in the monthly average |
| Commodities | Commodity price index, total, monthly average | World Bank Pink Sheet | change in the monthly average |
| Bitcoin | Coinbase Bitcoin price, `CBBTCUSD`, last day of the month | FRED (Coinbase) | change in price; starts December 2014 |
| Real estate | FHFA US house price index, purchase-only, seasonally adjusted, `HPIPONM226S` | FRED (FHFA) | change in the index; published about two months late |

**Liquidity:** the balance sheets of the three largest central banks with free data: the Federal Reserve (`WALCL`), the ECB (`ECBASSETSW`) and the Bank of Japan (`JPNASSETS`). They are converted to US dollars with `DEXUSEU` and `DEXJPUS` and added up. Each month is converted at that month's own end-of-month exchange rate, never at today's rate, so the sum is what the balance sheets were worth in dollars at the time. **How liquidity is distributed** is each bank's share of that total. Also used: US broad money, M2 (`M2SL`), and the federal funds rate (`FEDFUNDS`).

**Storage** (part of [open question 6](../open-questions.md)): the files are downloaded into `data/raw/` the first time they are needed, and that folder is not committed. The terms for the French data are not confirmed, so no raw data is committed at all.

## Alternatives and why they were dropped

All reasons are Claude Code's.

- **MSCI ACWI for equities.** The standard global index, but its data is licensed, not free.
- **Prices of exchange-traded funds from Yahoo Finance.** Market prices at month end for every class, but Yahoo's terms forbid most reuse, and the data comes from scraping its pages.
- **The IMF commodity index on FRED.** Usable with a citation, but the World Bank file holds both gold and the commodity index, under CC BY 4.0.
- **The S&P/Case-Shiller house price index.** Copyrighted by S&P; FHFA's index is public domain.
- **Global M2, or China's central bank.** No free series with this history on FRED; adding them means another source to parse and check.

## Consequences

- Bonds and real estate are US measures; equities are developed markets only.
- The bond return is an approximation from the yield, not a bond index. The duration of 8.5 is close to that of a 10-year bond at the yields seen since 2008.
- Gold and commodities are monthly averages, and the house price index is smoothed. Returns built this way carry on into the next month more than market prices do, which makes trend look more useful for those three classes. Real estate is also not something one can buy at the index.
- Bitcoin's data starts in 2015. The model predicts it only from 2019-03, once it has 36 months of its own ([0035](0035-the-core-model-ridge-per-asset-on-trend-and-liquidity-tested-walk-forward.md)), so the test mixes a five-class period and a six-class period (experiment E001).
- Liquidity counted in US dollars rises when the dollar falls, even if no central bank changed its balance sheet.
- The figures are published at different times. The model has to use each one only from when it was known ([0035](0035-the-core-model-ridge-per-asset-on-trend-and-liquidity-tested-walk-forward.md)).
- Open questions 2 and 3 are settled and have left the list.
