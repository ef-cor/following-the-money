---
status: accepted
date: 2026-12-05
proposer: Claude Code
topic: analysis
---
# 0035: The core model: a ridge regression per asset class on trend and liquidity, tested month by month against simple baselines

- Decided by: proposed by Claude Code. The target and the one-month horizon are the author's answer on the attention page ("which asset class does best relative to the others over the next month"). Everything else is Claude Code's. Accepted by the author in the chat on 2026-12-06.

## Context

The model is the heart of the project ([0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md)). It predicts which asset classes should do well and where the money should flow ([0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md)). The data is in [0034](0034-free-monthly-data-for-the-assets-and-liquidity-not-committed.md). There are only about 18 years of monthly data, and a handful of liquidity cycles in them.

## Decision

- **Target.** For each asset class, its return over the next month minus the average return of all the asset classes that month: its *relative return*. The asset class with the highest predicted relative return is the one expected to do best.
- **Where the money should flow** is read from the same predictions. Each asset class gets a share in proportion to its predicted relative return if that is positive, and none otherwise; if no prediction is positive, all get equal shares. This is the output of a model built for a course, not advice. Whether it is a forecast of flows or a suggested allocation stays [open question 12](../open-questions.md).
- **Inputs.**
  - Trend: the asset class's own return over the last 1, 3 and 12 months.
  - Liquidity: the growth of the three central banks' combined balance sheet over 3 and 12 months; the change in the Federal Reserve's share of it over 3 months (how liquidity is distributed); US M2 growth over 12 months; the change in the federal funds rate over 3 months.
- **Only what was known.** Liquidity inputs are used one month late, because central bank and money figures are published days to weeks after the period. Real estate figures are used two months late. A month's relative returns enter the training data only two months later, once every series for that month is published.
- **Model.** One ridge regression per asset class. A ridge regression is a linear regression whose coefficients are pulled towards zero. The inputs are standardised on the training data, and the strength of the pull (alpha) is fixed in advance at 50. It is written in a few lines of NumPy.
- **Test.** The test is month by month, as if run live. Each month the models are fitted on all earlier months from January 2008, then predict the next month. The first prediction is made once 60 months are available, and an asset class takes part once it has 36 months of its own. The model is compared with three things:
  - chance;
  - "last month's best stays best";
  - the same model without the liquidity inputs, which shows what liquidity adds.
  
  The measures are how often the predicted best is the actual best, the average monthly rank correlation between predicted and actual relative returns, and the return of holding the predicted best compared with holding all equally. The question, the method and what counts as success are written in [the experiment log](../experiments.md) (E001) before the first run.

## Alternatives and why they were dropped

All reasons are Claude Code's.

- **Gradient boosting, random forests or a neural network.** With about 200 months and a handful of cycles they would fit noise, and they are harder to explain in the Q&A.
- **Predicting the best asset class directly, as one of six classes.** It throws away how far apart the asset classes are and leaves few examples per class.
- **One model for all asset classes together.** It could share what the classes have in common, but the classes react differently to the same conditions, and one model per class is easier to read.
- **scikit-learn's ridge regression.** The same calculation, as a new dependency, for what NumPy does in a few lines.
- **Using every figure from the date it describes.** It would let the model see data before it was published, and make it look better than it could be live.

## Consequences

- The model is simple on purpose. A weak or absent effect is a possible and reportable result.
- The comparison with "trend only" answers whether liquidity adds anything, which is the project's question.
- Results are recorded as experiment E001, after the `analysis-reviewer` subagent has checked the code ([0028](0028-reviews-run-on-results-and-once-at-the-end.md)).
- The latest prediction and the suggested shares are written to a file for the briefing to use ([0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md)).
