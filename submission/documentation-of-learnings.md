# Following the money: global liquidity and asset rotation

**Documentation of learnings**

MPMD2.3 Emerging Technologies and AI

[Name] · [Matriculation number] · [Date]

Code: https://github.com/ef-cor/following-the-money

---

## 1. Topic, question and approach

**Topic.** The amount of central bank money in the system ("liquidity") and its effect on six asset classes: global equities, government bonds, gold, Bitcoin, commodities and real estate.

**Question.** Can a model predict which asset class does best next month from each class's recent trend and from global liquidity? And does liquidity add anything beyond trend?

**Approach.**

- **Data:** free monthly series from 2008. Liquidity is the combined balance sheet of the Federal Reserve, the ECB and the Bank of Japan in US dollars, plus US M2 and the federal funds rate.
- **Model:** one ridge regression per asset class. It predicts the class's return next month relative to the average of all six.
- **Test:** month by month, as if run live. Every figure is used only from the month it was published. The model is compared with chance, with the rule "last month's best stays best", and with the same model without liquidity.
- **Experiments:** the question, the method, the pass rule and my expectation were written down before each run.
- **Way of working:** a coding agent (Claude Code) wrote nearly all the code. I decided what was built.

**Scope.** The project was built in two days. I had also planned a descriptive analysis of growth since 2008 and an LLM that writes a briefing from the results. Both are designed (decisions 0040 and 0041) but not built. The exposé is handed in with this submission, not before the start as the course asks, because no time was left before the deadline.

**Touchpoints with the lecture:** machine learning (a regularised regression tested against baselines) and LLM agents, assessed with the concepts of Part 1 in section 8.

## 2. What I found

Experiment E001, 163 months (March 2013 to September 2026):

| | Picked the best class | Rank correlation | t |
|---|---|---|---|
| Model (trend and liquidity) | 27.6% | 0.077 | 1.85 |
| Model without liquidity | 31.9% | 0.066 | 1.47 |
| "Last month's best stays best" | 28.2% | 0.133 | 3.20 |
| Chance | 18.1% | | |

- **Does the model predict the ranking? Inconclusive.** My pass rule was t of 2.0 or more and more hits than the simple rule. It met neither.
- **Does liquidity add anything? Not supported.** The model without liquidity ranked as well (difference 0.012, t 0.34).
- **The simple rule was the most robust result,** positive in 12 of 14 years.
- **The model's edge over chance comes from Bitcoin.** Before Bitcoin joins in 2019 the model is at chance (18.1% against 20%). Afterwards it picks Bitcoin in 60 of 91 months.
- **Experiment E002** trained the same model from 2004 and scored 210 months. The verdicts did not change (t 1.70; liquidity t −0.31).

This is a null result for my main idea. It does not show that liquidity leaves prices alone: the test looks one month ahead only and could only have detected a large effect.

## 3. Most important learnings

1. **A simple baseline is the real test.** Against chance alone, 27.6% against 18.1% would have looked like success. Against "last month's best stays best" it is not.
2. **Write the pass rule before the run.** With t at 1.85 it would have been easy to argue for a lower threshold afterwards. Because the rule was written first, the answer is "inconclusive" and I cannot talk myself out of it.
3. **More rows are not more evidence.** I wanted weekly data to get more data points. Weeks from the same years add little, because liquidity moves slowly, and 47 extra months (E002) did not strengthen the result either.
4. **One overall number hides where a result comes from.** The split at Bitcoin's entry and the count by calendar year changed how I read the hit rate.
5. **With a coding agent, my attention is the bottleneck, not the code.** The agent produced more than I could read and decide on.

## 4. Solutions tried, and why

| Chosen | Instead of | Because |
|---|---|---|
| Liquidity and asset rotation, monthly | My first outline: next-day stock forecasts with paper trading | Next-day returns are close to unpredictable, and a few weeks of paper trades show nothing |
| Ridge regression per asset class | Gradient boosting, random forest, a trained neural network | With about 200 months and few liquidity cycles a flexible model would fit noise, and it is harder to explain |
| Predicting relative return | Classifying the best of six | A class label throws away how far apart the classes are and leaves few examples per class |
| Month-by-month test with publication delays | Using each figure from the date it describes | The model would see data before it was published and look better than it could be live |
| Free series (FRED, World Bank, French Data Library) | MSCI ACWI, Yahoo Finance prices, Case-Shiller | Licensed or copyrighted. The cost: gold and commodities are monthly averages and house prices are smoothed, which may flatter the simple rule (untested) |
| More months (E002, from 2004) | Weekly data | Three of the six classes have no free weekly series back to 2008 |
| A pretrained time-series model (Chronos-3), planned as E003, not run | Training a network on my GPU | Too little data to train one. Known limit: 143 of the 163 test months lie inside Chronos-3's training period |
| Four roles: I route each idea to an Architect agent (plan with options) and a Marquee agent (critique) before the Builder agent builds it | The agent proposing and building in one step | I wanted to see alternatives and objections before anything was built |

Each choice has a decision record with its alternatives (Appendix B).

## 5. What mattered most for success

Writing each experiment down before running it, and having a separate reviewer agent check the code and the conclusion before a result was recorded. Three things were caught this way:

- **A scoring fault.** The first run scored months in which some classes had no realised return yet. Both runs are in the log, with the same verdicts.
- **The Bitcoin split and the concentration in a few years.** The reviewer found both. Without it, only the overall hit rate would have been reported.
- **A wrong count.** "9 of 14 years positive" was 8, because a year summing to exactly zero was counted as positive.

A test in the code also checks that no prediction uses data published after it was made.

## 6. My contribution

My contribution is direction and judgement, not code. The topic and the change away from stock forecasting are mine. So are the decision to put a prediction model at the centre, the target (the best class over the next month), the idea of more data that led to E002, and the wish to test a neural network. I designed the four roles and the rule that nothing is built without my go-ahead. I rejected several of the agent's proposals, for example that I explain every module back before it is kept. The model's design, the code and the wording of the records are Claude Code's.

## 7. Biggest challenge

**Keeping control of a project in which the agent works faster than I can decide and read.**

- **Process took the time the product needed.** Of about 35 commits, 8 touch the model, its results or the experiment log. The tooling for roles, pages and records is about 4,700 lines with its tests; the model is about 2,200. The briefing writer, which I had called the product, was not built.
- **More than 30 decision records existed before any analysis code.** I set a bar for what deserves a record and cut 38 to 19.
- **Understanding code I did not write.** The agent first proposed that I explain every module back; I rejected that, because the code already exceeded what I could read. A written brief with an independent review for every piece of work, then briefs as a reading guide, were too expensive and slowed development. I ended with one walkthrough at the end and a Pedagogue agent that answers my questions.
- **Independent review is limited.** Every role is the same model with different instructions. The Marquee found real faults in plans, but it is not a full second opinion.

## 8. Coding agents as an emerging technology

Seen with the concepts of Part 1, this project is one data point. **Maturity:** as a tool that writes and tests code under automatic checks, the agent worked in a real setting, the upper end of the Technology Readiness scale. As something that steers a project it is not mature: it noted costs but carried out whatever I prioritised. **Hype:** the expectation that an agent "builds the project" did not hold; the work moved from writing code to deciding and understanding. **Diffusion:** the relative advantage (speed) is large, but compatibility with a rule such as "explain every line you hand in" is low.

## 9. What I would change

- Build the smallest complete result first (data, model, one experiment) and add process only where a problem shows the need.
- Hand in the exposé first and limit the question to the model.
- Fix the asset classes by a rule set in advance: Bitcoin was chosen in 2026, with its rise known.
- Use month-end market prices for every class, so that averaging cannot help the simple rule.
- Work out before the run how large an effect the test can detect.

## 10. AI usage

| Tool | Used for |
|---|---|
| Claude Code (Claude Opus 5.5 and Claude Fable 5.2), 5 and 6 December 2026 | Nearly all code and tests; choosing the data sources and reading their terms; the model's design; the wording of decision records and experiment entries; the first draft of this documentation and of the slides |
| Claude Code as Architect, Marquee, Pedagogue and reviewers (Claude Opus 5.5; one helper on Claude Haiku 5.5) | Plans with options, critiques of plans, checks of code and statistics, answers to my questions |

The decisions are mine. Appendix C lists every session.

---

## References

**Data** (downloaded when the model runs; not redistributed)

- Board of Governors of the Federal Reserve System, via FRED (Federal Reserve Bank of St. Louis): `WALCL`, `DEXUSEU`, `DEXJPUS`, `M2SL`, `FEDFUNDS`, `DGS10`. Public domain. https://fred.stlouisfed.org
- European Central Bank, via FRED: `ECBASSETSW`. Copyrighted, used with citation.
- Bank of Japan, via FRED: `JPNASSETS`. Copyrighted, used with citation.
- Coinbase, via FRED: `CBBTCUSD`. Copyrighted, used with citation.
- Federal Housing Finance Agency, via FRED: `HPIPONM226S`. Public domain.
- Kenneth R. French Data Library: Developed 3 Factors (`Mkt-RF`, `RF`). Free download; the library states no terms. https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
- World Bank, Commodity Price Data (the Pink Sheet): gold price and total commodity index. CC BY 4.0. https://www.worldbank.org/en/research/commodity-markets

**Software**

- Python 3.14 (PSF License 2.0); pandas 3.1.2 (BSD-3-Clause); NumPy 2.5.5 (BSD-3-Clause); openpyxl 3.1.5 (MIT); pandas-stubs (BSD-3-Clause).
- uv 0.12.3 (MIT or Apache-2.0); ruff 0.17.6 (MIT); pytest 9.2.0 (MIT); mypy 2.4.1 (MIT).
- SQLite 3.53.1 (public domain), for the Pedagogue's private notes.
- Claude Code 2.1.335 and the models Claude Opus 5.5, Claude Fable 5.2 and Claude Haiku 5.5, Anthropic (proprietary).
- Obsidian (proprietary, free to use), for reading the decision records.

The full list, with identifiers, first dates and the date each licence was read, is `knowledge/sources.md` in the repository.

**Course material:** lecture MPMD2.3 Emerging Technologies and AI, for the concepts used in section 8.

---

## Appendix A: Results

Full entries, with the method written before each run, are in `knowledge/experiments.md`. A page for business readers is `results/e001_report.html`.

**Measures.** Hit rate: how often the class predicted best was the best. Rank correlation (IC): the monthly Spearman correlation between predicted and realised relative returns, averaged; t = mean / (standard deviation / √n).

**E001 by period**

| Period | Chance | Model: hit rate, IC | Without liquidity | Simple rule |
|---|---|---|---|---|
| 2013-03 to 2019-02, 72 months, 5 classes | 0.200 | 0.181, 0.042 | 0.250, 0.004 | 0.236, 0.175 |
| 2019-03 to 2026-09, 91 months, 6 classes | 0.167 | 0.352, 0.106 | 0.374, 0.115 | 0.319, 0.100 |

By calendar year, the model's rank correlation is positive in 8 of 14 years, exactly zero in 1 and negative in 5 (t 1.36 with each year as one observation). The simple rule is positive in 12 of 14 (t 4.35).

**E002: the same model trained from 2004, 210 months (April 2009 to September 2026)**

| | Hit rate | Rank correlation | t |
|---|---|---|---|
| Model | 0.295 (62 months) | 0.067 | 1.70 |
| Without liquidity | 0.290 (61) | 0.076 | 1.95 |
| Simple rule | 0.267 (56) | 0.131 | 3.62 |
| Chance | 0.186 | | |

- Liquidity: difference −0.009, t −0.31. Not supported.
- Longer training window against E001's on the same 163 months: difference −0.016, t −0.73. Not supported.
- E002 was designed after E001's result was known. The entry says so, and it was the only variant run.

**Caveats that apply to both**

- Bitcoin was chosen with hindsight.
- The house price index and M2 are used as revised today, not as first published.
- Gold and commodities are monthly averages; the house price index is smoothed and cannot be bought.
- The bond return is approximated from the 10-year yield with a duration of 8.5.
- Holding the model's pick is not a return an investor could have earned: 33.2% a year at 42.1% volatility and a 60.1% maximum drawdown, against 10.8%, 11.1% and 20.6% for holding all equally (Sharpe 0.75 against 0.82).

## Appendix B: Decision records

Each record is a file in `knowledge/decisions/` with the context, the decision, the alternatives and why they were dropped, and who decided.

| No. | Decision |
|---|---|
| 0001 | Topic is global liquidity and asset rotation, not daily stock forecasting |
| 0006 | Default starting date 2008 |
| 0007 | Six asset classes |
| 0008 | The briefing writer is the central product |
| 0009 | Set up the AI tooling up front |
| 0010 | Python with uv, ruff, pytest and mypy |
| 0017 | Files only the author reads are not committed |
| 0023 | The agent commits its own finished work |
| 0026 | A model that predicts the flow of money is at the heart |
| 0027 | No briefs per piece of work; one walkthrough at the end |
| 0028 | Reviews run on results, and once at the end |
| 0029 | The attention list is a local interactive web page |
| 0032 | The model predicts strong asset classes and flows, and the briefing uses it |
| 0033 | How decisions are recorded |
| 0034 | Free monthly data for the assets and liquidity, not committed |
| 0035 | The core model: ridge per asset class on trend and liquidity, tested month by month |
| 0036 | Work moves through four roles, and the author routes every step |
| 0037 | The page runs the roles as Claude Code without a chat window |
| 0038 | Each role has its own page; the Architect offers options and the Marquee discusses |
| 0039 | More data from more months, not weeks: E002 trains from 2004 |
| 0040 | The source of growth is measured as each asset class against the money supply (not built) |
| 0041 | The briefing takes its causes from dated central bank announcements (not built) |

Smaller choices have one line each in `knowledge/decisions/minor-decisions.md`.

## Appendix C: AI usage by session

The full log, with every file each session wrote, is `knowledge/ai-usage.md`.

| Date | Tool and model | Used for |
|---|---|---|
| 5 Dec | Claude Code, Claude Fable 5.2 | Critique of the first outline; project brief, first decision records, Python tooling, hooks, skills and reviewer agents |
| 5 Dec | Claude Code, Claude Opus 5.5 | Questions on AI tooling; a hook that reminds the agent to commit |
| 5 Dec | Claude Code, Claude Opus 5.5 (one subagent on Claude Haiku 5.5) | The attention page; data sources and their terms; the core model, its tests and experiment E001; the statistical review of E001 |
| 5 Dec | Claude Code, Claude Opus 5.5 | Reorganising the decision records for reading in Obsidian |
| 5 Dec | Claude Code, Claude Opus 5.5 | The roles Architect, Marquee and Pedagogue and their pages |
| 6 Dec | Claude Code, Claude Opus 5.5, with the Architect and the Marquee | A page per role; clean-up of the records; the E001 page for business readers; experiment E002 and its review; the plan for E003 |
| 6 Dec | Claude Code, Claude Fable 5.2 | A status report before the submission; the first draft of this documentation and of the slides |

## Appendix D: What was not verified

- The publication delays the model uses come from memory, not from release calendars.
- Corrections made after a review were checked by the automatic checks only, not reviewed again.
- The terms of the French Data Library are not confirmed, so no raw data is in the repository.
- The licences of the two GitHub actions used in continuous integration are not confirmed.
- Facts the Pedagogue agent looked up on the web were not checked by anyone.

## Appendix E: Code

The repository is handed in with this documentation. `README.md` describes its layout: `following_money/` (the model), `tests/`, `results/`, `knowledge/` (brief, decisions, sources, experiment log, AI usage log) and `tools/` (the pages for the roles).
