# Experiment log

One entry per experiment, numbered in order. The question, method and expectation are written **before** the run; the result and verdict after. Entries are not edited once they have a result: a changed method gets a new entry. The `experiment` skill describes the procedure.

## E001: Does trend plus liquidity predict which asset class does best next month?

- Date: 2026-12-05. Written before the model was run. Before writing it, the data files were downloaded only to read their first and last dates and column names; no return, feature or result had been computed.
- Question: Does a ridge regression per asset class, on its own trend and on global liquidity, predict which asset class does best over the next month? Is it better than chance, better than "last month's best stays best", and better than the same model without liquidity ([0035](decisions/0035-the-core-model-ridge-per-asset-on-trend-and-liquidity-tested-walk-forward.md))?
- Method:
  - **Data.** The series of [0034](decisions/0034-free-monthly-data-for-the-assets-and-liquidity-not-committed.md), monthly, as downloaded on the day of the run.
  - **Returns.**
    - Equities: (Mkt-RF + RF) / 100.
    - Bonds: y(m-1)/100/12 - 8.5 × (y(m) - y(m-1))/100, where y is `DGS10` on the last trading day of the month.
    - Gold and commodities: the change in the monthly average.
    - Bitcoin: the change in the month-end price.
    - Real estate: the change in the index.
  - **Target month.** From 2008-01. A month's returns enter training only two months later.
  - **Inputs at decision time t** (the end of month t, predicting month t+1).
    - Trend: for each asset class, the sum of log(1 + r) over its last 1, 3 and 12 known months. The last known month is t for every class except real estate, for which it is t-2. A monthly average for month t counts as known at the end of month t.
    - Liquidity, as of the end of month t-1: the log change of L over 3 and 12 months; the change of the Fed's share of L over 3 months; the log change of M2 over 12 months; the change of `FEDFUNDS` over 3 months.
    - L, the liquidity total: `WALCL` + `ECBASSETSW` × `DEXUSEU` + `JPNASSETS` × 10^8 / `DEXJPUS` (all in US dollars), each the last value in the month.
  - **Model.** Ridge regression per asset class:
    - inputs standardised on the training rows, and the target centred on its training mean;
    - alpha = 50;
    - target: the asset class's return minus the mean return of all classes with a return that month.
  - **Walk-forward.** At each t, fit on target months up to t-2 and predict t+1. Predictions start when 60 target months are available. An asset class takes part once it has 36 training rows.
  - **Months scored.** Every predicted month in which all taking-part classes have a realised return.
  - **Measures.**
    - Hit rate: the predicted best equals the actual best.
    - Mean monthly Spearman rank correlation (IC) between predicted and realised returns, with t = mean / (sd / sqrt(n)).
  - **Comparisons.**
    - Chance: the mean of 1/k, where k is the number of classes taking part.
    - Momentum: the classes ranked by their last known 1-month return.
    - Trend only: the same ridge without the five liquidity inputs.
  - **Secondary, not used for the verdict.** IC per asset class. Holding the predicted best compared with holding all equally: annualised mean, volatility, Sharpe ratio over RF, maximum drawdown.
- Counts as support:
  - (a) The model predicts relative performance: mean IC > 0 with t ≥ 2.0, and a hit rate above both chance and momentum.
  - (b) Liquidity adds something: the mean of the monthly IC(full) - IC(trend only) is > 0 with t ≥ 2.0.
- Counts as no support: for (a), a mean IC ≤ 0, or t < 1.0, or a hit rate not above chance; for (b), a mean difference ≤ 0 or t < 1.0. Anything between is inconclusive.
- Expectation, written beforehand: a weak signal. Mean IC between 0 and 0.1 with t below 2, a hit rate near chance, and liquidity adding little at a one-month horizon, so (a) and (b) inconclusive or not supported. Trend may look stronger for gold, commodities and real estate, because averaged and smoothed series carry on into the next month ([0034](decisions/0034-free-monthly-data-for-the-assets-and-liquidity-not-committed.md)).
- Result (second run, 2026-12-05; 163 months scored, 2013-03 to 2026-09; written to `results/e001_summary.json` and `results/e001_scores.csv`):

  | | Hit rate | Mean IC | t |
  |---|---|---|---|
  | Full model | 0.276 (45 months) | 0.077 | 1.85 |
  | Trend only | 0.319 (52) | 0.066 | 1.47 |
  | Momentum | 0.282 (46) | 0.133 | 3.20 |
  | Chance | 0.181 | | |

  IC(full) - IC(trend only): mean 0.012, t 0.34.

  - **Split at the month Bitcoin starts being predicted (2019-03).** It joins after 36 usable months, not in 2015 as [0034](decisions/0034-free-monthly-data-for-the-assets-and-liquidity-not-committed.md) says of its data.

    | Period | Chance | Full model hit rate, IC | Trend only | Momentum | IC full - trend only |
    |---|---|---|---|---|---|
    | 2013-03 to 2019-02, 72 months, 5 classes | 0.200 | 0.181, 0.042 | 0.250, 0.004 | 0.236, 0.175 | +0.037 |
    | 2019-03 to 2026-09, 91 months, 6 classes | 0.167 | 0.352, 0.106 | 0.374, 0.115 | 0.319, 0.100 | -0.009 |

  - **The full model chose Bitcoin as the best class in 60 of the 91 months** in which Bitcoin took part. Bitcoin was the best in 36 of them.
  - **The model's IC rests on a few years.** Four calendar years (2017, 2020, 2021 and 2025) sum to 14.8 of the total summed IC of 12.6; the other ten years sum to -2.2. With each calendar year taken as one observation, the model's t is 1.36: 9 of 14 years are positive. Momentum's t is 4.35, with 12 of 14 years positive.
  - **Secondary measures.** IC per asset class: equities 0.00, real estate 0.04, bonds 0.11, gold 0.12, commodities 0.13, Bitcoin 0.13. Holding the predicted best: mean 0.332 a year, volatility 0.421, Sharpe 0.75, maximum drawdown 0.601. Holding all equally: 0.108, 0.111, 0.82, 0.206.
- Verdict:
  - (a) **Inconclusive.** The mean IC is above 0 but t is 1.85, below 2.0. The hit rate is above chance but not above momentum: 45 against 46 months, a difference well inside the noise, since the standard error of each hit rate is about 0.035. Before Bitcoin joins, the model is at chance. After it joins, the model's edge over chance comes largely from choosing Bitcoin often.
  - (b) **Not supported.** t is 0.34. The five liquidity inputs did not improve the one-month ranking in this model. That is not the same as "liquidity does not move asset prices". The test could only have detected a large improvement: with a standard deviation of about 0.43 in the monthly difference, t = 2 needed a mean difference of about 0.068.
- Notes:
  - **First run, and a fix to the scoring.** The first run scored 165 months (2013-03 to 2026-11): full 0.279, IC 0.072 (t 1.73); trend only 0.315, 0.058 (t 1.30); momentum 0.285, 0.135 (t 3.27); difference 0.014 (t 0.42). It had scored months in which some predicted classes had no realised return yet. That was against the method written above, and `compared()` in `following_money/evaluate.py` was changed to follow it. This was found after the first result was seen; both runs give the same verdicts.
  - **Changes that do not touch the measures above:**
    - the newest prediction is the newest month with all six classes (`latest()` in `run.py`);
    - the per-class IC uses the same months as the scoring (its first run had included two unscored months);
    - the unfinished current month is left out of the data;
    - the scores file now records which class was predicted best and which actually was.
  - **Checked by the `analysis-reviewer` subagent** (Claude Opus 5.5) before this verdict was written. It confirmed both verdicts under the rules above, and found the period split, the concentration in a few years and the points below. The figures in the split and the yearly blocks were recomputed from `results/e001_scores.csv` by a script, not taken from the review.
  - **Untested explanations.** That momentum does well because gold and commodities are monthly averages and the house price index is smoothed is a hypothesis; E001 did not test it. That the full model's ranking comes mostly from each class's average past relative return (the regression's unshrunk intercept), not from trend or liquidity, is also a hypothesis, suggested by the model doing far worse than momentum before 2019 although it has last month's return as an input. Testing either needs a new entry written before it is run.
  - **Hindsight in the choice of classes.** Bitcoin was chosen in 2026, when its rise was known, and the model learns its average outperformance from 2015 to 2018.
  - **Revised data.** The house price index and M2 are downloaded as revised today, not as first published, so the real estate and liquidity inputs contain some information from after each decision month.
  - **Equities are taken as known at the end of each month.** The prices were public then, but the French file arrives one to two months later. So the newest complete prediction, made at the end of 2026-10 for 2026-11, describes a month that is already over.
  - **Bond returns** use a duration of 8.5. It is computed for a 10-year bond at par (between 8.2 and 9.0 for yields of 2 to 4 per cent), not quoted from a source.

## E002: Does training from 2004 instead of 2008 change E001's verdicts or improve its ranking?

- Date: 2026-12-06. Written before E002 was run, and before the code that runs it existed. It was designed **after** E001's result was known: E001's (a) came out at t 1.85, just short of 2.0. It comes from the author's idea to give the model more data points. Weekly data was looked at and dropped, because three of the six classes have no free weekly series back to 2008 ([0039](decisions/0039-more-data-from-more-months-not-weeks-e002-trains-from-2004.md)). This is the only variant that will be run.
- Question: E001's model, learning from target months from 2004-02 instead of 2008-01:
  - (a) does it predict relative performance, and (b) does liquidity add something, over all its scored months?
  - (c) does a training window that starts in 2004 improve the ranking on E001's months?
- Method:
  - **Everything as in E001, word for word, except the first target month** the full model and the trend-only model learn from: 2004-02 instead of 2008-01. 2004-02 is the first target month with every input. `WALCL` starts on 2002-12-18, and the 12-month liquidity change at decision month 2004-01, used one month late, needs the total for 2002-12.
  - **Same data files as E001** (downloaded 2026-12-05, in `data/raw/`). Same inputs, alpha 50, minimums (60 months; 36 per class) and thresholds. Run in December 2026, so that the unfinished current month is the same one E001 left out.
  - **Months scored.** The first prediction is expected for 2009-04, which gives about 210 months, 2009-04 to 2026-09:
    - 163 of them are E001's months (2013-03 to 2026-09);
    - 47 are new (2009-04 to 2013-02). All of them have five classes, because Bitcoin joins at 2019-03 in both runs.
  - **(c).** On the months both experiments score: the monthly IC(E002 full) − IC(E001 full), with t as in E001. E001's full model is fitted again in the same run, on the same files.
- Results to report:
  - E001's table (hit rate, mean IC and t for the full model, trend only and momentum, and chance) and the difference IC(full) − IC(trend only):
    - over all of E002's scored months;
    - on E001's months only;
    - on the 47 new months, with their own t.
  - (c): mean difference, t and number of months.
  - **Calendar years.** How many years are scored, how many have a positive mean IC, and t with each year's mean IC as one observation (as E001's entry did: t 1.36, 9 of 14 years). Given for all of E002's months, and for E002 on E001's months.
  - **Class averages.** Each class's average relative return over the training rows of the full model's fit that predicts 2013-03 (the regression's intercept), in both runs.
  - **Checks:**
    - training rows per class at the first prediction (expected: 60 for each of the five classes);
    - Bitcoin's predictions are the same in both runs;
    - the spread (standard deviation) of each liquidity input over decision months 2004-01 to 2007-12, against 2008-01 onwards;
    - re-running E001 with the new code leaves `results/` unchanged.
  - Secondary, as in E001: IC per class, and holding.
  - **Added before the run, after the `analysis-reviewer` read the code** (2026-12-06). None of these changes a verdict rule:
    - Next to (c): in how many of the shared months the two models rank the classes differently, and pick a different best; and (c)'s difference counted by calendar years (years, positive, zero, t). E002's fits hold all of E001's rows plus a fixed block of early months, so the differences cluster in the early shared months and the monthly t overstates the evidence.
    - A year whose mean is exactly zero is counted as zero, not as positive. Rank correlations of five or six classes are fractions such as 9/35, so a year can sum to exactly zero. That is what happened in E001: its "9 of 14 years positive" is really 8 positive, 1 exactly zero (2022) and 5 negative. Its t of 1.36 by years does not change.
    - E002 refuses `--refresh`, and it stops if E001's model, fitted again in the same run, does not score exactly as `results/e001_scores.csv` says. Either case would mean the data or the month had changed.
- Counts as support:
  - (a) and (b): E001's rules, over all of E002's scored months.
  - (c): mean IC(E002 full) − IC(E001 full) > 0 with t ≥ 2.0.
- Counts as no support:
  - (a) and (b): E001's rules.
  - (c): a mean difference ≤ 0, or t < 1.0, or no t at all because the two models rank the classes the same way in every month.
  - Anything between is inconclusive. A mean difference below 0 with t ≤ −2.0 counts as no support, and will be reported as "the earlier start made the ranking worse".
- How the verdicts will be read, written beforehand:
  - **E002 does not change E001's verdicts.** E001 stays the model of record, and its prediction feeds the briefing. E002 is a second reading.
  - **If E002's (a) passes**, it will be reported as: "With training from 2004, the model passes on 210 months, 163 of which are E001's; the test was designed after E001's result." It will not be called an independent second pass, and the 47 new months' own figures will be given next to it.
  - **What (c) can and cannot show.** (c) measures whether the longer window ranks better on the same months. It cannot tell whether that comes from learning trend and liquidity better or from different class averages. The years 2004 to 2007 change each class's average relative return, which the ridge regression does not shrink. That is why the class averages at 2013-03 are reported.
- Expectation, written beforehand:
  - **The new months.** All 47 have five classes. In E001's five-class months the model was at chance: hit rate 0.181 against 0.200, and IC 0.042 against momentum's 0.175.
  - **(a).** If the new months look like that, the mean IC is about (12.63 + 47 × 0.042) / 210 ≈ 0.069. With E001's monthly standard deviation of about 0.54, t ≈ 1.9. Hits come to about 45 + 8.5 ≈ 53.5 for the model, against 46 + 11 ≈ 57 for momentum; momentum's hits on E001's months cannot change. So (a) most likely stays **inconclusive**, because the hit rate is not above momentum's, whatever t does.
  - **(b)** not supported.
  - **(c)** uncertain in sign and size. With standardised inputs the coefficients shrink by about n / (n + 50). That factor is 0.55 at E001's first prediction (60 rows) and 0.68 at E002's fit for the same month (107 rows), and the class averages also change with the window.
  - These figures are a rough estimate (by the Marquee, in its review of the plan), not a calculation on E002's data.
- Result:
- Verdict:
- Notes:

## Template

```markdown
## E001: Short title

- Date:
- Question:
- Method: data, period, exact calculation
- Counts as support:
- Counts as no support:
- Result:
- Verdict: supported | not supported | inconclusive
- Notes:
```
