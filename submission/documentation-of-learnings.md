# Following the money: global liquidity and asset rotation

**Building a prediction model with AI coding agents: documentation of learnings**

MPMD2.3 Emerging Technologies and AI

Gaurav Sharma · 604340 · 07-12-2026

Code: https://github.com/ef-cor/following-the-money

---

## 1. Topic, questions and approach

**Topic.** How software is built with AI coding agents today, explored by building one project that way with Claude Code [11]: a model of the central bank money in the system ("liquidity") and its effect on six asset classes (global equities, government bonds, gold, Bitcoin, commodities and real estate). The project has two tiers, and each has its own question.

**Tier 1, the way of building.** How must a codebase, its tools and its rules be set up so that an AI agent can work on a hard question while I keep every decision and can explain the result?

**Tier 2, the problem.** Can a model predict which asset class does best next month from each class's recent trend and from global liquidity, and does liquidity add anything beyond trend? This question is close to impossible to answer well, so a null result was likely from the start.

**Approach, tier 1.** Claude Code wrote nearly all the code. Since the project is also a study of how an AI-first codebase is built, I had the tooling set up at the start and changed it as the work showed what made sense and what did not:

- **standing instructions and a knowledge repository** that every agent session reads first: project brief, decision records, sources with licences, an experiment log and an AI usage log;
- **automatic checks:** formatter, linter and type checker on every file the agent edits, 177 tests, and continuous integration;
- **reviewer agents** that check code and statistical conclusions before a result is recorded;
- **four roles:** I route each idea to an Architect agent (a plan with options) and a Marquee agent (a critique of the plan); the Builder agent builds only after my go-ahead. A Pedagogue agent answers my questions about the code or the topics related to software development and finance.

**Approach, tier 2.** The data are free monthly series from 2008 [1–7]. One ridge regression per asset class predicts the class's return next month relative to the average of all six. The test runs month by month, as if live, and uses every figure only from the month it was published. The model is compared with chance, with the rule "last month's best stays best", with the same model without liquidity, and with Chronos-3 [13], a pretrained neural forecaster used without any training on my data. The method, pass rule and expectation were written down before each run. On top of the model, Claude Opus 5.5 writes a monthly briefing for business readers from the figures the code computes, the model's prediction and the dated rate decisions of the Federal Reserve and the ECB [1, 2].

**Scope.** Three experiments were run, and the briefing writer has written two briefings, both of November 2026. The charts of the planned descriptive analysis are not built.

**Touchpoints with the lecture.** LLM agents, machine learning (a regularised regression against baselines, a pretrained model) and an LLM application with a versioned prompt and evidence retrieved by date.

## 2. What I found

**Tier 1.** The agent's work became reliable through checks that run without my asking for them. Four code reviews by a reviewer agent returned 11 to 14 findings each, among them 8 defects in code or tests, and the statistics reviewer changed what the experiments and the briefing report. Criticism before building was also worth its cost: the Marquee found faults in all three plans it reviewed for real work.

**Tier 2.** The test covers 163 months, from March 2013 to September 2026:

| | Picked the best class | Rank correlation | t |
|---|---|---|---|
| Ridge model (trend and liquidity) | 27.6% | 0.077 | 1.85 |
| Ridge model without liquidity | 31.9% | 0.066 | 1.47 |
| Chronos-3 (each class's own past returns) | 29.4% | 0.160 | 4.09 |
| Chronos-3 with liquidity | 33.1% | 0.130 | 3.28 |
| "Last month's best stays best" | 28.2% | 0.133 | 3.20 |
| Chance | 18.1% | | |

My pass rule was a t of 2.0 or more and more hits than the simple rule. The ridge model met neither, so whether it predicts the ranking is inconclusive. Its edge over chance comes from Bitcoin: before Bitcoin joins in 2019 it is at chance, and afterwards it picks Bitcoin in 60 of 91 months. Training it from 2004, which gives 210 test months, did not change the verdicts. Chronos-3 passed the rule, but with only two hits more than the simple rule (48 against 46), and it is not shown to rank better than the simple rule (t 0.68) or the ridge model (t 1.97). Most of the 163 months also lie inside its own training period. Liquidity added nothing in any of the three experiments (t 0.34, −0.31 and −0.99). This does not show that liquidity has no effect on prices, as the test looks one month ahead only and could only have detected a large effect.

In both briefings, every number in the text appears in the input the LLM was given, and the later one reports that Bitcoin, the model's first choice for November, fell the most of the classes published so far.

## 3. Most important learnings

1. Since the agent writes the code, the amount of code soon exceeds what I can read, and my attention becomes the limit of the project. The way of working has to tell me why each decision was taken and where my attention is needed.
2. The agent's work can be trusted to the extent that something other than its author has checked it. My rule is that it reports what was checked, by what, and what was not.
3. Process has a cost as well. A brief for every piece of work and a record for every choice took more time than they gave back, so I dropped both.
4. A model has to be compared with a simple rule, and its pass rule written before the run. Against chance alone, 27.6% against 18.1% looks like a success; against "last month's best stays best" it does not.
5. With about 200 months of data, what a model has learned elsewhere can count for more than what it learns here. Chronos-3, never trained on my data, passed the test that the ridge model did not, and the expectation written before its run was wrong.
6. An LLM that writes about data has to be told what its evidence can show. The dates of rate decisions show that a move came after a decision, and never that the decision caused it.

## 4. Solutions tried, and why

| Chosen | Instead of | Because |
|---|---|---|
| Four roles, and I route every step | The agent proposing and building in one step | I wanted to see options and objections before anything was built |
| One code walkthrough at the end, and full records only for decisions that matter | Explaining each module back; a brief for every piece of work; a record for every choice | The code exceeded what I could read, and briefs and records slowed development |
| Liquidity and asset rotation, monthly | My first outline: next-day stock forecasts with paper trading | Next-day returns are close to unpredictable, and a few weeks of paper trades show nothing |
| Ridge regression per asset class, on monthly data | Gradient boosting, random forest, a trained neural network; weekly data | With about 200 months and few liquidity cycles a flexible model would fit noise; three classes have no free weekly series |
| Free series [1–7] | MSCI ACWI, Yahoo Finance prices, Case-Shiller | Licensed or copyrighted. In return, gold and commodities are monthly averages |
| A pretrained model (Chronos-3), as a comparison only | Training a network on my GPU; letting it replace the regression | Too little data to train one; most of its test months lie inside its own training period |
| Claude Opus 5.5 through Claude Code for the briefing, with official rate decisions as evidence | The Claude API; a local open model; a hand-made list of announcements | No API key or new dependency was needed; a list chosen by hand brings the chooser's view of what mattered |

## 5. What mattered most for success

The most important aspect was that each experiment was written down before it ran, and that a separate reviewer agent checked the code before the run and the conclusion before it was recorded. The reviewer showed that the ridge model is at chance before Bitcoin joins, where otherwise only the overall hit rate would have been reported. It found a count of positive years that was wrong by one. In the briefing it found twelve problems, among them a forecast for a month already over that was shown without its outcome.

## 6. My contribution

The way of working is my main contribution. I designed the roles after the levels of data modelling: the Author decides what is built (the conceptual step), the Architect decides with what (the logical step), and the Marquee looks for the faults before anything is executed. I set the rule that nothing is built without my go-ahead, asked for a page on which I make these decisions and can reason with the Marquee, and dropped what did not work. On the problem, the topic, the target, and the requests for more data and for a neural network are mine. The model's design, the code and the wording of the records are Claude Code's.

## 7. Biggest challenge

The biggest challenge was to keep control of a project in which the agent works faster than I can read and decide.

The first problem was understanding code I did not write. Explaining every module back and a brief for every piece of work were both dropped. What remains is one walkthrough of the whole codebase at the end, and the Pedagogue for questions in between.

The second problem was time. The tooling of the first tier is about 4,700 lines with its tests, slightly more than the code of the second tier (about 4,300), and most of it was built first. The briefing writer therefore came last and has been run for one month only.

Two limits remained. The agent's own safety rules did not accept an answer on my page as approval of a decision, so it still asked for my word in the chat. Every role is also the same model with different instructions, which makes the Marquee less than a full second opinion.

## 8. Coding agents as an emerging technology

In this one project, seen with the concepts of Part 1, the agent worked in a real setting as a tool that writes and tests code under automatic checks, which is the upper end of the Technology Readiness scale. As something that steers a project it is not mature, as it pointed out costs but carried out whatever I gave priority to. The expectation that an agent builds the project by itself did not hold: the work moved from writing code to deciding and understanding. For diffusion, the relative advantage in speed is large, while compatibility with a rule such as "explain every line you hand in" is low.

## 9. What I would change

I would run the smallest complete result of the second tier, from the data to a briefing, on the first day, so that each piece of process is tried on real work at once. I would write the exposé before starting and name both tiers in it, and give the critic's role to a different model, so that its review is more independent. For the model, I would fix the asset classes by a rule set in advance, as Bitcoin was chosen in 2026 with its rise known, and work out before the run how large an effect the test can detect.

## 10. AI usage

| Tool | Used for |
|---|---|
| Claude Code [11] (Claude Opus 5.5 and Claude Fable 5.2), 5 to 7 December 2026 | Nearly all code and tests; the choice of data sources; the model's design; the wording of records and experiment entries; the drafts of this documentation and of the slides |
| Claude Code as Architect, Marquee, Pedagogue and reviewers (Claude Opus 5.5; one helper on Claude Haiku 5.5) | Plans with options, critiques of plans, checks of code and statistics, answers to my questions |
| Claude Opus 5.5 inside the product; Chronos-3 [13] | Writing the briefings; the pretrained forecaster in the comparison |

The decisions are mine. Every session is logged in `knowledge/ai-usage.md`.

---

## References

**Data** (downloaded when the code runs; not redistributed)

- [1] Board of Governors of the Federal Reserve System, via FRED (Federal Reserve Bank of St. Louis): `WALCL`, `DEXUSEU`, `DEXJPUS`, `M2SL`, `FEDFUNDS`, `DGS10`, and the target rate `DFEDTAR` and `DFEDTARU`. Public domain. https://fred.stlouisfed.org
- [2] European Central Bank, via FRED: `ECBASSETSW`, and the key rates `ECBDFR` and `ECBMRRFR`. Copyrighted, used with citation.
- [3] Bank of Japan, via FRED: `JPNASSETS`. Copyrighted, used with citation.
- [4] Coinbase, via FRED: `CBBTCUSD`. Copyrighted, used with citation.
- [5] Federal Housing Finance Agency, via FRED: `HPIPONM226S`. Public domain.
- [6] Kenneth R. French Data Library: Developed 3 Factors (`Mkt-RF`, `RF`). Free download; the library states no terms. https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
- [7] World Bank, Commodity Price Data (the Pink Sheet): gold price and total commodity index. CC BY 4.0. https://www.worldbank.org/en/research/commodity-markets

**Software and models**

- [8] Python 3.14 (PSF License 2.0); pandas 3.1.2 (BSD-3-Clause); NumPy 2.5.5 (BSD-3-Clause); openpyxl 3.1.5 (MIT); pandas-stubs (BSD-3-Clause).
- [9] uv 0.12.3 (MIT or Apache-2.0); ruff 0.17.6 (MIT); pytest 9.2.0 (MIT); mypy 2.4.1 (MIT).
- [10] SQLite 3.53.1 (public domain), for the Pedagogue's private notes.
- [11] Claude Code 2.1.335 and the models Claude Opus 5.5, Claude Fable 5.2 and Claude Haiku 5.5, Anthropic (proprietary). https://github.com/anthropics/claude-code
- [12] Obsidian (proprietary, free to use), for reading the decision records. https://obsidian.md
- [13] Amazon, Chronos-3 base (`amazon/chronos-3-base`, 473M parameters, Apache-2.0), https://huggingface.co/amazon/chronos-3-base, run with chronos-forecasting 3.0.0 (Apache-2.0), PyTorch 2.15.0 and Transformers 5.26.0 (Apache-2.0). Used in the comparison only.

The sources were accessed between 5 and 7 December 2026. The full list, with identifiers, first dates and the terms of each source, is `knowledge/sources.md` in the repository.

**Course material**

- [14] Lecture MPMD2.3 Emerging Technologies and AI, for the concepts used in section 8.

---

## Appendix A: The way of working (tier 1)

Each piece is in the repository and has a decision record that says why it is there.

| Piece | Where | What it does |
|---|---|---|
| Standing instructions and knowledge repository | `CLAUDE.md`, `knowledge/` | The rules and the knowledge every agent session starts from |
| Skills | `.claude/skills/` | Four fixed procedures: record a decision, register a source before using it, write an experiment down before running it, log the session's AI usage |
| Hooks | `.claude/hooks/` | Run by the tool, not by the agent: format, lint and type-check every edited Python file, remind the agent of uncommitted work, pass my answers from the page to the agent |
| Reviewers and roles | `.claude/agents/`, `tools/roles.py` | `analysis-reviewer` and `code-reviewer`; Architect, Marquee and Pedagogue |
| Role pages | `tools/` | A local web page per role, on which I route ideas, pick between the Architect's options, reply to the Marquee's objections and ask the Pedagogue |
| Automatic checks | `tests/`, `.github/workflows/ci.yml` | 177 tests; lint, format check, type check and tests on every push |

An idea starts on my page. I send it to the Architect, who returns a plan with decision points and a recommendation for each. I pick, and send the plan to the Marquee, who returns objections and a verdict. I agree or disagree with each objection, and only my go-ahead lets the Builder start. The Marquee reviewed three plans for real work, each with the verdict "go with conditions":

| Plan | Examples of what the Marquee found |
|---|---|
| A page that reports the first experiment to business readers | The overall hit rate would hide that the model is at chance before Bitcoin joins; a module name clashed with an existing function |
| More data for the ridge model | Nine objections, all accepted, among them that the reviewer must read the code before the run and not after |
| A pretrained forecaster (Chronos-3) | 143 of the 163 test months lie inside the pretrained model's training period, so it can only be a comparison |

## Appendix B: Results (tier 2)

The full entries, with the method written before each run, are in `knowledge/experiments.md`. A page for business readers is `results/e001_report.html`.

**Measures.** The hit rate is how often the class predicted best was the best. The rank correlation is the monthly Spearman correlation between predicted and realised relative returns, averaged over the months; t is its mean divided by its standard error.

**Settings.** The ridge strength (alpha) is 50, fixed before the run and not tuned. The inputs are each class's own return over 1, 3 and 12 months and five liquidity inputs, used one month late. The first prediction is made once 60 months are available, and a class takes part once it has 36 months of its own. Chronos-3 base (473M parameters) forecasts each class on its own from its monthly returns since 2007, on the CPU, and its median forecast is used.

**By period** (hit rate, rank correlation)

| Period | Chance | Ridge model | Ridge without liquidity | Chronos-3 | Simple rule |
|---|---|---|---|---|---|
| 2013-03 to 2019-02, 72 months, 5 classes | 0.200 | 0.181, 0.042 | 0.250, 0.004 | 0.250, 0.194 | 0.236, 0.175 |
| 2019-03 to 2026-09, 91 months, 6 classes | 0.167 | 0.352, 0.106 | 0.374, 0.115 | 0.330, 0.132 | 0.319, 0.100 |

By calendar year, with each year as one observation, the rank correlation is positive in 8 of 14 years for the ridge model (t 1.36), in 12 of 14 for the simple rule (t 4.35) and in 13 of 14 for Chronos-3 (t 5.67).

**The ridge model trained from 2004** (experiment E002, 210 months from April 2009): hit rate 0.295, rank correlation 0.067, t 1.70. Without liquidity: 0.290, 0.076, 1.95. The simple rule: 0.267, 0.131, 3.62. Chance: 0.186.

**Chronos-3 against the others** (experiment E003, differences in rank correlation): against the ridge model +0.082 (t 1.97, inconclusive); against the simple rule +0.026 (t 0.68, not supported); with the liquidity inputs −0.029 (t −0.99, not supported). Its ranking is not a copy of the simple rule's: the two rankings correlate at 0.49. In the 20 months after its training cutoff its rank correlation is 0.106 (t 0.86), against 0.189 for the ridge model. The expectation written before the run was a rank correlation between the ridge model's and the simple rule's. A second run gave identical forecasts.

**The briefing writer.** Two briefings of November 2026 were written, at about $0.20 each. They are kept locally and not committed, because they hold downloaded values.

## Appendix C: Limits and what was not verified

- Bitcoin was chosen with hindsight. The house price index and M2 are used as revised today, not as first published.
- Gold and commodities are monthly averages, which may flatter the simple rule (untested); the house price index is smoothed and cannot be bought; the bond return is approximated from the 10-year yield with a duration of 8.5.
- Holding the ridge model's pick is not a return an investor could have earned: 33.2% a year at 42.1% volatility and a 60.1% maximum drawdown, against 10.8%, 11.1% and 20.6% for holding all six equally (Sharpe 0.75 against 0.82).
- The first run of the ridge model scored months in which some classes had no realised return yet. It was corrected, and both runs are in the log, with the same verdicts.
- The publication delays the model uses come from memory, not from release calendars.
- Corrections made after a review were checked by the automatic checks only, not reviewed again.
- For Chronos-3, the reviewer read the code before the run; the reading of its result follows the rules written beforehand and was not reviewed.
- In the briefings, a script checked that every number appears in the input. That each number is used for the right class and with the right sign was read once by the agent, not checked by a program.
- The terms of the French Data Library are not confirmed, so no raw data is in the repository. The licences of the two GitHub actions used in continuous integration are not confirmed either.
- Facts the Pedagogue agent looked up on the web were not checked by anyone.
