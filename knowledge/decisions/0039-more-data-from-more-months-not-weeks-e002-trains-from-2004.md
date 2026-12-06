---
status: accepted
date: 2026-12-06
proposer: architect
topic: analysis
---
# 0039: More data from more months, not weeks: experiment E002 trains from 2004

- Decided by: the author asked on 2026-12-06 whether the model could use weeks instead of months, to have more data points. The Architect proposed getting them from more months instead. On the attention page the author picked that option (P1 = A) and kept E001 as the model of record (P2 = A). After the Marquee's review the author agreed with all nine of its objections and gave the go-ahead. In the chat on 2026-12-06 the author chose to build E002 first and to leave a page per experiment until after the briefing writer. The author accepted the record in the chat on 2026-12-06.

## Context

E001 ([the experiment log](../experiments.md)) left verdict (a) inconclusive at t 1.85 on 163 scored months, and the project's known limit is that 2008 to 2026 hold few independent liquidity cycles. The author asked whether weekly data would give the model more data points to learn from and to be tested on ([0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md), [0035](0035-the-core-model-ridge-per-asset-on-trend-and-liquidity-tested-walk-forward.md)).

## Decision

- **The model stays monthly. The extra data comes from more months.** Experiment E002 is E001's model with the first target month moved from 2008-01 to 2004-02. That is the first month with every input, because the Fed's balance sheet (`WALCL`) starts on 2002-12-18 and the 12-month liquidity change needs a year of it. E002 gets 47 more months to learn from and 47 more scored months (2009-04 to 2013-02, the years of QE1 to QE3).
- **E002 runs beside E001, not instead of it.** The start month is a parameter of `walk_forward()` ([`following_money/model.py`](../../following_money/model.py)), and `run --experiment E002` writes `results/e002_*` ([`following_money/run.py`](../../following_money/run.py)). E001's recorded results do not change. E001 stays the model of record, and only it writes the prediction the briefing reads.
- **E002 was written down before it ran**, with a third verdict that asks the author's question directly. (c) asks whether the longer training window ranks the classes better on E001's own months.

## Alternatives and why they were dropped

The reasons are the Architect's, checked by the Marquee, unless marked otherwise.

- **Weekly data, predicting next week.** Three of the six classes have no free weekly series back to 2008:
  - the World Bank's gold and commodity prices are monthly averages;
  - the FHFA house price index is monthly;
  - LBMA gold left FRED on 31 January 2022, and Wilshire's REIT indexes on 3 June 2024.

  The weekly stand-ins start in 2011 or 2012 and measure something else: a covered-call index on a gold fund, listed real-estate shares, and crude oil. A weekly six-class model would then score only from about 2018, which covers fewer liquidity cycles than E001, not more. It would also change the one-month horizon of [0035](0035-the-core-model-ridge-per-asset-on-trend-and-liquidity-tested-walk-forward.md) and three of the classes of [0034](0034-free-monthly-data-for-the-assets-and-liquidity-not-committed.md).
- **Weekly data, predicting the next four weeks.** It keeps the one-month question but has the same data problem. The rows overlap by three weeks in four, so the test would need a correction, and the real gain is small.
- **More rows from the same years, in any form.** Liquidity moves slowly. Cutting a month into four weeks makes the predictable part of each period about four times smaller but the noise only about twice as small, so the expected t stays about the same. New years add new episodes; more rows from the same years mostly do not. Pooling the six classes into one regression was dropped for the same reason, and because [0035](0035-the-core-model-ridge-per-asset-on-trend-and-liquidity-tested-walk-forward.md) chose one model per class to keep it readable.
- **Stay monthly and only record why weeks do not work.** It costs nothing to build but adds no evidence. The author chose to run E002. The Marquee had noted that this option might be the better use of the remaining days if the hope was a pass rather than a record of what more months do.
- **Move the start of E001 itself.** The experiment log forbids editing a recorded result, and E001's business page and its tests are pinned to that result.
- **A start before 2004-02.** It would need another source for the Fed's balance sheet before December 2002.
- **Re-tuning the inputs, alpha or thresholds along with the start.** Then a changed verdict could not be put down to the extra months alone.

## How it was checked

The Marquee reviewed the third version of the plan and gave GO WITH CONDITIONS. The author agreed with all nine objections.

- The two conditions:
  - the `analysis-reviewer` checked the new code before E002 ran, not after;
  - E002's expectation was rewritten as verdicts, showing that all 47 new months have five classes. In those months E001's model was at chance, so (a) most likely stays inconclusive on the hit rate whatever t does.
- The concerns:
  - The entry says how a pass would be reported, since 163 of E002's months are E001's.
  - It phrases (c) as a question about the training window and reports each class's average relative return, because (c) cannot separate better learning from different class averages.
  - It reports calendar years as well as months.
- The objections about the page work are moot for now. The author chose in the chat to build E002 first and leave the pages until after the briefing writer.

## Consequences

- E002 is a second reading. E001's verdicts, the briefing's prediction and E001's business page are unaffected.
- The run command takes `--experiment`, and `results/` holds E002's summary and scores next to E001's.
- E002 has no business page yet. The author asked for one page per experiment. That work, and its choices (one generated template, links between the pages), waits until after the briefing writer.
- Weekly data stays out of the project. If the Q&A asks why, this record answers.
