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
  - **Correction, 2026-12-06: the count of positive years above is wrong.** 2022's twelve rank correlations sum to exactly zero, and rounding error (a mean of 1.85e-17) counted it as positive. E001 had 8 positive years, 1 at exactly zero and 5 negative, not "9 of 14 years are positive". Its t of 1.36 by years does not change. Momentum's "12 of 14" stands; its 2024 is also exactly zero, and it was not counted as positive. The analysis-reviewer found the error while checking E002's code. The business page (`results/e001_report.html`) was corrected with the author's agreement.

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
- Result (first and only run, 2026-12-06; 210 months scored, 2009-04 to 2026-09; written to `results/e002_summary.json` and `results/e002_scores.csv`). The code was committed before the run (commit 86a47eb).
  - **The checks that E002 used E001's data.**
    - Before the run, E001 was run again with the new code, and its three results files did not change (git showed no difference).
    - In the run, E001's full model was fitted again on the same files, and its scored months, hits and ICs matched `results/e001_scores.csv`. That check covers the full model only.

  | All 210 months | Hit rate | Mean IC | t |
  |---|---|---|---|
  | Full model | 0.295 (62 months) | 0.067 | 1.70 |
  | Trend only | 0.290 (61) | 0.076 | 1.95 |
  | Momentum | 0.267 (56) | 0.131 | 3.62 |
  | Chance | 0.186 | | |

  IC(full) − IC(trend only): mean −0.009, t −0.31.

  - **By part of the period** (hit rate with hits in brackets, then mean IC with its t):

    | Months | Chance | Full model | Trend only | Momentum | IC full − trend only |
    |---|---|---|---|---|---|
    | E001's months, 2013-03 to 2026-09, 163 | 0.181 | 0.313 (51), 0.061 (t 1.41) | 0.294 (48), 0.058 (t 1.34) | 0.282 (46), 0.133 (t 3.20) | +0.004 (t 0.11) |
    | New months, 2009-04 to 2013-02, 47, 5 classes | 0.200 | 0.234 (11), 0.087 (t 0.95) | 0.277 (13), 0.138 (t 1.55) | 0.213 (10), 0.123 (t 1.69) | −0.051 (t −1.06) |

    On the same 163 months, E001's own models had: full 45 hits, mean IC 0.077; trend only 52 hits, 0.066.
  - **(c) E002's full model against E001's, on E001's 163 months:**
    - mean IC difference −0.016, t −0.73;
    - the two models ranked the classes differently in 126 of the 163 months, and picked a different best in 25;
    - by calendar year, the difference is positive in 7 of 14 years, none at zero, t −0.58.
  - **Calendar years** (each year's mean IC as one observation):
    - E002, all months: 12 of 18 years positive, 1 at zero (2018), t 1.55.
    - E002 on E001's months: 9 of 14 positive, 1 at zero, t 1.04.
    - E001: 8 of 14 positive, 1 at exactly zero (2022), t 1.36.
  - **Class averages in the fit that predicts 2013-03** (mean monthly relative return over the training rows; E002 107 rows, E001 60):

    | | Equities | Bonds | Gold | Commodities | Real estate |
    |---|---|---|---|---|---|
    | E002 | −0.0012 | −0.0023 | +0.0069 | +0.0035 | −0.0069 |
    | E001 | −0.0030 | +0.0012 | +0.0089 | −0.0002 | −0.0068 |

  - **Checks:**
    - 60 training rows for each of the five classes at the first prediction, made at the end of 2009-03.
    - Bitcoin's predictions are identical in both runs (largest difference 0.0).
    - The liquidity inputs varied less in decision months 2004-01 to 2007-12 than from 2008-01 on (standard deviations):
      - liquidity_3: 0.037 against 0.059;
      - liquidity_12: 0.062 against 0.137;
      - fed_share_3: 0.009 against 0.021;
      - m2_12: 0.008 against 0.048;
      - fed_funds_3: 0.30 against 0.45.
  - **Secondary.** IC per asset class: equities −0.01, real estate −0.01, bonds 0.05, gold 0.10, commodities 0.13, Bitcoin 0.13. Holding the predicted best: mean 0.272 a year, volatility 0.381, Sharpe 0.68, maximum drawdown 0.555. Holding all equally: 0.108, 0.100, 0.95, 0.206.
  - **Added after the run, not asked for in the entry.** Computed from `results/e002_scores.csv` and `results/e001_scores.csv` by a script, at the analysis-reviewer's prompting:
    - **Split at the month Bitcoin joins (2019-03, the same in both runs):**
      - 119 five-class months: the full model hit 30 times (0.252, chance 0.200), mean IC 0.045; momentum hit 27 times, IC 0.155.
      - 91 six-class months: 32 hits (0.352, chance 0.167), mean IC 0.096; momentum 29 hits, IC 0.100. The model picked Bitcoin in 58 of these months; Bitcoin was the best in 36.
    - **Where E002's extra hits on E001's months come from.**
      - In the 25 months where the two models picked a different best, E002 was right 8 times and E001 twice.
      - 7 of those 8 fall in 2013–2018, and 6 of the 8 are commodities. In the 19 such months in 2013–2018, E002 picked commodities 13 times, gold 5 and equities once; E001 picked equities 8 times, gold 6 and bonds 5.
      - All six extra hits are in E001's five-class months (19 hits against 13 in 72 months). Yet the mean IC in those months fell, from 0.042 to 0.017.
    - **Model against momentum, month by month, over all 210 months.** Only the model hit in 39 months, only momentum in 33.
- Verdict:
  - (a) **Inconclusive.** The mean IC is above 0, but t is 1.70, below 2.0 and below E001's 1.85. Unlike in E001, the hit rate is above momentum's, 62 against 56 months, but the gap is within the noise: only the model hit in 39 months and only momentum in 33, so the gap of 6 is about 0.7 standard errors (√72 / 210 ≈ 0.040 against 0.029). This does not change E001's verdict.
  - (b) **Not supported.** The mean difference is −0.009, t −0.31, over 210 months, 163 of which are E001's. On the 47 new months alone it is −0.051 (t −1.06). As in E001, the test could only have found a large effect: the monthly difference has a standard deviation of about 0.41, so t = 2 needed a mean difference of about 0.057.
  - (c) **Not supported.** The mean difference is −0.016, t −0.73, so on E001's own months the longer window ranked slightly worse by IC. The rules do not count this as "worse", because t is above −2.0.
    - It did change the predictions: 126 of the 163 months were ranked differently, 25 with a different best.
    - On a measure that is not (c)'s, it went the other way. The longer window picked the best class more often on those months, 51 against 45 hits; in the 25 months with a different best, E002 was right 8 times and E001 twice. This came mostly from choosing commodities in 2013–2018, in line with commodities' higher average once 2004–2007 is included. That cause is untested.
  - **Against the expectation:**
    - (a) came out inconclusive, as expected, and t fell short, as the estimate also had it (about 1.9; actual 1.70). The hit rate, which the estimate expected below momentum's, came out above it.
    - The estimate expected 45 + 8.5 hits. Of the 62, the extra came mostly from E001's months (51, not 45), and only 2.5 from the new months (11, not 8.5).
    - The mean IC landed near the estimate (0.067 against 0.069), but that is two errors cancelling out. The new months did better than assumed (0.087 against 0.042), and E001's months did worse (0.061 against 0.077; a summed IC of 9.97 against 12.63).
    - (b) came out as expected. (c) came out negative and small.
  - **The answer to the author's question.** Training from 2004 gave the model 47 more months to learn from and 47 more to be tested on, but no stronger evidence that it ranks the classes well. The signs are mixed:
    - the monthly t fell (1.70 against 1.85);
    - the hits rose, above momentum's;
    - the yearly t rose over all of E002's months (1.55 against 1.36), but fell on E001's own months (1.04).

    Two explanations fit and neither was tested. One is that the years 2004 to 2007 add little about liquidity: its inputs varied less then, the balance-sheet and rate inputs between 40 and 67 per cent as much as from 2008 on, and M2 about a sixth as much. But the trend-only model, which has no liquidity inputs, also changed on E001's months (IC 0.066 to 0.058, 52 to 48 hits). The other is that the longer window mainly moved each class's average, as the commodities picks suggest.
- Notes:
  - **Checked by the `analysis-reviewer` subagent** (Claude Opus 5.5) twice. It read the code before the run; its findings are listed above, under "Added before the run". It then read the result and a draft of this verdict before they were recorded. It confirmed every figure and the three verdicts. The draft's interpretation was rewritten on its findings: the extra hits and where they come from, the mixed signs, the expectation's two cancelling errors, and the paired noise in (a).
  - **Changes after the run that do not touch the measures above.** The check that E001's refit matches its recorded scores now compares with no relative tolerance (it had used numpy's default of 1e-5); it was confirmed again on the same files and still passes. The NaN cleaning also looks inside lists. A test now checks that E002 refuses `--refresh`.
  - **What (c) cannot say.** The class averages moved with the window: bonds from +0.0012 to −0.0023 a month, commodities from −0.0002 to +0.0035. As the entry said beforehand, (c) cannot tell a change from better learning apart from a change in these averages.
  - **E002's zero year (2018)** is a mean of −0.0 after rounding, that is, exactly zero; its ICs sum to 0.
  - **E001's caveats apply unchanged**, and now also to 2004–2007: revised house prices and M2, hindsight in choosing Bitcoin, monthly averages for gold and commodities, and the French equity file arriving late.

## E003: Does a pretrained neural forecaster (Chronos-3), used zero-shot, rank the asset classes better than the ridge and the simple rule?

- Date: 2026-12-07. Written before any forecast on real data, and before the code that runs it existed. The only forecasts so far were on made-up data, to time the model (below). It was designed **after** E001's result was known: the author asked for a neural network after reading it. The plan is the Architect's, reviewed by the Marquee (GO WITH CONDITIONS), with the author's choices (`minor-decisions.md`, 2026-12-06): comparison only, so whatever E003 shows, E001's ridge stays behind the briefing; each class's history from 2007-01, like the ridge's; numbered E003 because E002 is taken. This is the only configuration that will be run. Another try would be a new entry.
- Question:
  - (c) Does Chronos-3, reading only each asset class's own past monthly returns, predict which class does best next month?
  - (d) Does it rank the classes better than E001's ridge, and better than the simple rule "last month's best stays best"?
  - (e) Does it rank better when it also reads E001's five liquidity inputs?
- Method:
  - **Model.** Amazon's Chronos-3 base (`amazon/chronos-3-base`, commit `82143e8cca0640097599f53020829e66423e1f20`, 473M parameters), used as it is: no training or fine-tuning on our data, no text. Package `chronos-forecasting` 3.0.0, torch 2.15.0 (CPU build), on the CPU. The time limit set in the plan was 2 hours for the whole run, trying base on the CPU first, then base on the GPU, then small on the CPU. A timing on made-up data (6 series of 230 months with 5 covariates, and 60 series of 200 months) projected about 62 minutes for base on the CPU, so base on the CPU is used.
  - **Settings, all fixed now:** `predict_df` with `prediction_length` 3, `quantile_levels` [0.5] (the median is the forecast), `cross_learning=False` (each class forecast on its own, so a forecast does not depend on which other series are in the batch), `freq` "MS", and every other argument at its default. That leaves `trend_differencing` on, which the package does by default for monthly data: a series with a clear trend is also forecast from its differences, and the two forecasts are averaged.
  - **Data.** The same files as E001 (downloaded 2026-12-05, in `data/raw/`), run in December 2026 so that the same unfinished month is left out. E003 refuses `--refresh`, and stops unless E001's full model, fitted again in the same run, scores exactly as `results/e001_scores.csv` says, and the trend-only model and momentum match `results/e001_summary.json`.
  - **What it reads at decision month t** (the end of month t, forecasting month t+1). For each asset class, its monthly log returns log(1 + r) from 2007-01 (from its first month, 2015-01, for Bitcoin) up to its last known month: t, or t − 2 for real estate (E001's `KNOWN_LAG`). With liquidity, also E001's five liquidity inputs (`model.liquidity_inputs`, already one month old) as past-only covariates, for the same months as the class's returns.
  - **Which step is used.** Step 1 + `KNOWN_LAG` of the forecast: step 1 (month t+1) for every class but real estate, step 3 (also month t+1) for real estate.
  - **Months.** Only the decision months and classes for which E001's ridge has a prediction (163 scored months, 2013-03 to 2026-09), as momentum is restricted in E001. The forecasts are turned into returns relative to the mean of the classes taking part (`model.relative_returns`), which changes no ranking, and are scored with E001's functions (`evaluate.score`).
  - **Measures and comparisons** as in E001: hit rate, mean monthly IC with t, chance. Compared with E001's full ridge (fitted again in the same run), momentum, and a stand-in that forecasts each class's context mean: the average of the log returns it reads, run through the same code with no network (the Marquee's O4). The run "Chronos alone" (no liquidity) is the one for (c) and (d); the run with liquidity is used for (e) and reported in full beside it.
- Results to report:
  - Both Chronos runs, the ridge, momentum, the context mean and chance: hit rate, mean IC and t.
  - The paired monthly IC differences of (d) and (e): mean, t and months.
  - **Splits:** before and after Bitcoin joins (2019-03); and before and after the training cutoff, predicted months to 2025-01 (143) against 2025-02 to 2026-09 (20). Over 20 months the standard error of a mean IC is about 0.12, so that split can show only a large collapse.
  - **Calendar years,** each year's mean IC as one observation (years, positive, zero, t), for Chronos alone and the ridge.
  - **How alike the rankings are:** the mean monthly rank correlation between Chronos alone's predictions and momentum's, and the context mean's. Above 0.9 will be reported as "a costly momentum" or "a costly average".
  - Secondary, as in E001: IC per class, and holding the predicted best against holding all equally.
  - **Repeat check:** the first 12 decision months forecast again (changed before the run to the whole run, below) in the same run; on the CPU the predictions must be identical. If they are not, that is reported, and the plan counts it as a failure.
  - **Added before the run, after the `analysis-reviewer` read the code** (2026-12-07). It found no leak of later data, no wrong forecast step and no misalignment. None of these changes a verdict rule:
    - **The repeat check** forecasts the whole run without liquidity a second time, not only its first 12 months. The main run sorts about 900 contexts by length into batches of 128, and a 12-month repeat would form one batch of a different shape, which on the CPU need not give bitwise-equal sums. With the same batches, identical forecasts are required, as written above. Whether the rankings are identical is reported beside it. The run with liquidity is not repeated (about half an hour).
    - **(d) and (e) are also counted by calendar years** (years, positive, zero, t), as E002 did for its (c). Both rankings may lean on slowly moving class averages, so the monthly t can overstate a pass. The verdicts stay on the monthly t, as written; the yearly count is reported next to them.
    - **The ranking similarity** is averaged over the 163 scored months only, leaving out months in which either side ranks all classes level.
    - **Guards:** the run stops if any method is scored on other months or a different number of classes than the ridge, or if Chronos-3's forecast months do not follow its contexts (step s is the s-th month after the last month it read).
    - **The expectation's last sentence is withdrawn:** `trend_differencing` fires only for a context whose straight-line fit explains at least 70% of its variance (the package's `trend.py`), which monthly returns almost never meet, so it would not explain Chronos-3 tracking momentum, and nothing in the run could test it.
    - E003 now refuses `--refresh` and any other option; before, it ignored them.
  - **Seen before the run:** a smoke test of the runner on the real data with the "last value" stand-in in place of Chronos-3 (which reproduced E001's momentum exactly: hit rate 0.282, mean IC 0.133, t 3.20) also printed the context-mean stand-in's figures: hit rate 0.282, mean IC −0.025 (t −0.59). The context mean was fixed in this entry before that; nothing was changed after seeing it.
  - **Not alike across classes, as in E001:** Bitcoin's contexts run 50 to 141 months against 72 to 237 for the others, and real estate is forecast three steps from a context that ends two months earlier. E001's data caveats apply unchanged: revised house prices and M2 (the run with liquidity reads M2's revised 12-month change), the late French equity file, and gold and commodities as monthly averages.
- Counts as support:
  - (c) Chronos alone: mean IC > 0 with t ≥ 2.0, and a hit rate above both chance and momentum.
  - (d) Against the ridge, and separately against momentum: the mean of the monthly IC(Chronos alone) − IC(other) is > 0 with t ≥ 2.0.
  - (e) The mean of the monthly IC(Chronos with liquidity) − IC(Chronos alone) is > 0 with t ≥ 2.0.
- Counts as no support: for (c), a mean IC ≤ 0, or t < 1.0, or a hit rate not above chance; for (d) and (e), a mean difference ≤ 0 or t < 1.0. Anything between is inconclusive. A difference with t ≤ −2.0 counts as no support and will be reported as "worse".
- Look-ahead: what Chronos-3 may have seen. Its training cutoff is 2025-01-15 (model card), so 143 of the 163 scored months fall inside its training period. Its training sources (`TRAINING_DATA.md`, read 2026-12-06) against the 13 series E003 reads:

  | Series E003 reads | In the training list? |
  |---|---|
  | Equities: Kenneth French developed-markets factors | no |
  | Bonds: 10-year Treasury yield, `DGS10` (Fed H.15) | not as such; the list has the US Treasury's Fiscal Service data (fiscaldata.treasury.gov), which holds other Treasury rate series: possible in part |
  | Gold: World Bank monthly average | no; the list has CFTC positions in futures, which include gold, but not prices |
  | Commodities: World Bank total index | not as such; EIA energy prices, which are parts of the index, are in the list: possible in part |
  | Bitcoin: Coinbase via FRED, `CBBTCUSD` | no |
  | Real estate: FHFA house prices, `HPIPONM226S` | no |
  | Fed balance sheet, `WALCL` | no |
  | ECB balance sheet, `ECBASSETSW` | possible: the list has "ECB statistics" without saying which |
  | Bank of Japan balance sheet, `JPNASSETS` | no |
  | Dollar per euro, `DEXUSEU` | possible: the ECB's statistics include its euro reference rates |
  | Yen per dollar, `DEXJPUS` | possible in part, through the ECB's yen rate against the euro |
  | US M2, `M2SL` | no |
  | Federal funds rate, `FEDFUNDS` | no |

  The M4 competition, also in the list, has anonymised finance and macro series up to 2018 that cannot be matched. GiftEvalPretrain and the Monash archive appear only through the subsets the list names, none of them financial. So the six return series were most likely not in its training data as such, but the model has learned from many series of the same kind and period, and three liquidity series may overlap. A pass will be read with this in mind, and the split at the cutoff reported beside it.
- How the verdicts will be read, written beforehand: E003 is a comparison. Whatever it shows, E001's ridge stays the model of record behind the briefing; using Chronos-3 there would be a new idea for the author, judged with the 20 clean months in view.
- Expectation, written beforehand (the Architect's, adopted by Claude Code): monthly returns are close to noise, so the median forecast of a series will sit near the level of its context. Chronos alone will then rank the classes much like the context mean (rank correlation above 0.7) and like the ridge, whose ranking E001 suspected comes mostly from class averages. Its mean IC will lie between the ridge's 0.077 and momentum's 0.133, so (c) inconclusive; (d) not supported against momentum and inconclusive or not supported against the ridge; (e) not supported. If it does track momentum instead, `trend_differencing` will be the likely reason.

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
