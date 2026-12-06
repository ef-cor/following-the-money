# Following the money: global liquidity and asset rotation

**Building a prediction model with AI coding agents: documentation of learnings**

MPMD2.3 Emerging Technologies and AI

Gaurav Sharma · [Matriculation number] · 07-12-2026

Code: https://github.com/ef-cor/following-the-money

---

## 1. Topic, questions and approach

**Topic.** How software is built with AI coding agents today, explored by building one project that way with Claude Code [11]: a model of the central bank money in the system ("liquidity") and its effect on six asset classes (global equities, government bonds, gold, Bitcoin, commodities and real estate). The project has two tiers, and each has its own question.

**Tier 1, the way of building.** How must a codebase, its tools and its rules be set up so that an AI agent can work on a hard question while I keep every decision and can explain the result?

**Tier 2, the problem.** Can a model predict which asset class does best next month from each class's recent trend and from global liquidity, and does liquidity add anything beyond trend? This question is close to impossible to answer well, so a null result was likely from the start.

**Approach, tier 1.** Claude Code wrote nearly all the code. Since the project is also a study of how an AI-first codebase is built, I had the tooling set up at the start and changed it as the work showed what made sense and what did not (Appendix A):

- **standing instructions and a knowledge repository** that every agent session reads first: project brief, decision records, sources with licences, an experiment log and an AI usage log;
- **automatic checks:** formatter, linter and type checker on every file the agent edits, 177 tests, and continuous integration;
- **reviewer agents** that check code and statistical conclusions before a result is recorded;
- **four roles:** I route each idea to an Architect agent (a plan with options) and a Marquee agent (a critique of the plan); the Builder agent builds only after my go-ahead. A Pedagogue agent answers my questions about the code or the topics related to software development and finance.

**Approach, tier 2.** The data are free monthly series from 2008 [1–7]. One ridge regression per asset class predicts the class's return next month relative to the average of all six. The test runs month by month, as if live, and uses every figure only from the month it was published. The model is compared with chance, with the rule "last month's best stays best", and with the same model without liquidity. The method, pass rule and expectation were written down before each run. On top of the model, Claude Opus 5.5 writes a monthly briefing for business readers from the figures the code computes, the model's prediction and the dated rate decisions of the Federal Reserve and the ECB [1, 2].

**Scope.** The briefing writer was built last and has written two briefings, both of November 2026. The charts of the planned descriptive analysis are not built (decision 0040). A third experiment, E003, with the pretrained forecaster Chronos-3 [13], is written down and its code is reviewed, but its single run had not finished when this text was written. The exposé is handed in with this submission, not before the start as the course asks, because no time was left.

**Touchpoints with the lecture.** LLM agents (section 8), machine learning (a regularised regression against baselines, a pretrained model) and an LLM application with a versioned prompt and evidence retrieved by date.

## 2. What I found

**Tier 1.** The agent's work became reliable through checks that run without my asking for them. Four code reviews by a reviewer agent returned 11 to 14 findings each, among them 8 defects in code or tests, and the statistics reviewer changed what both experiments and the briefing report (section 5). Criticism before building was also worth its cost: the Marquee found faults in all three plans it reviewed for real work (Appendix A).

**Tier 2.** Experiment E001 covers 163 months, from March 2013 to September 2026:

| | Picked the best class | Rank correlation | t |
|---|---|---|---|
| Model (trend and liquidity) | 27.6% | 0.077 | 1.85 |
| Model without liquidity | 31.9% | 0.066 | 1.47 |
| "Last month's best stays best" | 28.2% | 0.133 | 3.20 |
| Chance | 18.1% | | |

My pass rule was a t of 2.0 or more and more hits than the simple rule. The model met neither, so whether it predicts the ranking is inconclusive. That liquidity adds anything is not supported (t 0.34). The model's edge over chance comes from Bitcoin: before Bitcoin joins in 2019 the model is at chance (18.1% against 20%), and afterwards it picks Bitcoin in 60 of 91 months. Experiment E002 trained the same model from 2004 and scored 210 months, and the verdicts did not change (t 1.70; liquidity t −0.31). This null result does not show that liquidity has no effect on prices, as the test looks one month ahead only and could only have detected a large effect.

In both briefings, every number in the text appears in the input the LLM was given, and the second reports that Bitcoin, the model's first choice for November, fell the most of the classes published so far.

## 3. Most important learnings

1. Since the agent writes the code, the amount of code soon exceeds what I can read, and my attention becomes the limit of the project. The way of working has to tell me why each decision was taken and where my attention is needed.
2. The agent's work can be trusted to the extent that something other than its author has checked it. My rule is that it reports what was checked, by what, and what was not.
3. Process has a cost as well. A brief for every piece of work and a record for every choice took more time than they gave back, so I dropped both.
4. A model has to be compared with a simple rule, and its pass rule written before the run. Against chance alone, 27.6% against 18.1% looks like a success; against "last month's best stays best" it does not, and with t at 1.85 it would have been easy to argue for a lower threshold afterwards.
5. An LLM that writes about data has to be told what its evidence can show. The first prompt let it state a cause from timing alone; the second allows it to say only that a move came after a decision.

## 4. Solutions tried, and why

| Chosen | Instead of | Because |
|---|---|---|
| Four roles, and I route every step | The agent proposing and building in one step | I wanted to see options and objections before anything was built |
| One code walkthrough at the end, and full records only for decisions that matter | Explaining each module back; a brief for every piece of work; a record for every choice | The code exceeded what I could read, and briefs and records slowed development |
| Liquidity and asset rotation, monthly | My first outline: next-day stock forecasts with paper trading | Next-day returns are close to unpredictable, and a few weeks of paper trades show nothing |
| Ridge regression per asset class, on monthly data (from 2004 in E002) | Gradient boosting, random forest, a trained neural network; weekly data | With about 200 months and few liquidity cycles a flexible model would fit noise; three classes have no free weekly series |
| Free series [1–7] | MSCI ACWI, Yahoo Finance prices, Case-Shiller | Licensed or copyrighted. In return, gold and commodities are monthly averages |
| A pretrained model (Chronos-3), as a comparison only | Training a network on my GPU; letting it replace the regression | Too little data to train one; 143 of its 163 test months lie inside its own training period |
| Claude Opus 5.5 through Claude Code for the briefing, with official rate decisions as evidence | The Claude API; a local open model; a hand-made list of announcements | No API key or new dependency was needed; a list chosen by hand brings the chooser's view of what mattered |

Each choice has a decision record with its alternatives in `knowledge/decisions/`.

## 5. What mattered most for success

The most important aspect was that each experiment was written down before it ran, and that a separate reviewer agent checked the code and the conclusion before a result was recorded. The reviewer showed that the model is at chance before Bitcoin joins, where otherwise only the overall hit rate would have been reported. Its review of E002's code showed that "9 of 14 years positive" in E001 was 8, because a year summing to exactly zero had been counted as positive. In the first briefing it found twelve problems, among them a forecast for a month already over that was shown without its outcome.

## 6. My contribution

The way of working is my main contribution. I designed the roles after the levels of data modelling: the Author decides what is built (the conceptual step), the Architect decides with what (the logical step), and the Marquee looks for the faults before anything is executed. I set the rule that nothing is built without my go-ahead, asked for a page on which I make these decisions and can reason with the Marquee, and dropped what did not work. On the problem, the topic, the target, and the requests for more data and for a neural network that led to E002 and E003 are mine. The model's design, the code and the wording of the records are Claude Code's.

## 7. Biggest challenge

The biggest challenge was to keep control of a project in which the agent works faster than I can read and decide.

The first problem was understanding code I did not write. Explaining every module back and a brief for every piece of work were both dropped (section 4). What remains is one walkthrough of the whole codebase at the end, and the Pedagogue for questions in between.

The second problem was time. The tooling of the first tier is about 4,700 lines with its tests, slightly more than the code of the second tier (about 4,300), and most of it was built first. The briefing writer therefore came last and has been run for one month only.

Two limits remained. The agent's own safety rules did not accept an answer on my page as approval of a decision, so it still asked for my word in the chat. Every role is also the same model with different instructions, which makes the Marquee less than a full second opinion.

## 8. Coding agents as an emerging technology

In this one project, seen with the concepts of Part 1, the agent worked in a real setting as a tool that writes and tests code under automatic checks, which is the upper end of the Technology Readiness scale. As something that steers a project it is not mature, as it pointed out costs but carried out whatever I gave priority to. The expectation that an agent builds the project by itself did not hold: the work moved from writing code to deciding and understanding. For diffusion, the relative advantage in speed is large, while compatibility with a rule such as "explain every line you hand in" is low.

## 9. What I would change

I would run the smallest complete result of the second tier, from the data to a briefing, on the first day, so that each piece of process is tried on real work at once. I would hand in the exposé first and name both tiers in it, and give the critic's role to a different model, so that its review is more independent. For the model, I would fix the asset classes by a rule set in advance, as Bitcoin was chosen in 2026 with its rise known, and work out before the run how large an effect the test can detect.

## 10. AI usage

| Tool | Used for |
|---|---|
| Claude Code [11] (Claude Opus 5.5 and Claude Fable 5.2), 5 to 7 December 2026 | Nearly all code and tests; the choice of data sources; the model's design; the wording of records and experiment entries; the drafts of this documentation and of the slides |
| Claude Code as Architect, Marquee, Pedagogue and reviewers (Claude Opus 5.5; one helper on Claude Haiku 5.5) | Plans with options, critiques of plans, checks of code and statistics, answers to my questions |
| Claude Opus 5.5 inside the product | Writing the briefings |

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
- [13] Amazon, Chronos-3 base (`amazon/chronos-3-base`, 473M parameters, Apache-2.0), https://huggingface.co/amazon/chronos-3-base, run with chronos-forecasting 3.0.0 (Apache-2.0), PyTorch 2.15.0 and Transformers 5.26.0 (Apache-2.0). Used in experiment E003 only.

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
| A page that reports E001 to business readers | The overall hit rate would hide that the model is at chance before Bitcoin joins; a module name clashed with an existing function |
| E002, more data | Nine objections, all accepted, among them that the reviewer must read the code before the run and not after |
| E003, a pretrained forecaster | 143 of the 163 test months lie inside the pretrained model's training period, so it can only be a comparison |

## Appendix B: Results (tier 2)

The full entries, with the method written before each run, are in `knowledge/experiments.md`. A page for business readers is `results/e001_report.html`.

**Measures.** The hit rate is how often the class predicted best was the best. The rank correlation is the monthly Spearman correlation between predicted and realised relative returns, averaged over the months; t is its mean divided by its standard error.

**Settings.** The ridge strength (alpha) is 50, fixed before the run and not tuned. The inputs are each class's own return over 1, 3 and 12 months and five liquidity inputs, used one month late. The first prediction is made once 60 months are available, and a class takes part once it has 36 months of its own.

**E001 by period** (hit rate, rank correlation)

| Period | Chance | Model | Without liquidity | Simple rule |
|---|---|---|---|---|
| 2013-03 to 2019-02, 72 months, 5 classes | 0.200 | 0.181, 0.042 | 0.250, 0.004 | 0.236, 0.175 |
| 2019-03 to 2026-09, 91 months, 6 classes | 0.167 | 0.352, 0.106 | 0.374, 0.115 | 0.319, 0.100 |

By calendar year, the model's rank correlation is positive in 8 of 14 years, exactly zero in 1 and negative in 5 (t 1.36 with each year as one observation). The simple rule is positive in 12 of 14 (t 4.35).

**E002: the same model trained from 2004, 210 months** (April 2009 to September 2026). It was designed after E001's result was known, as its entry says, and it was the only variant run.

| | Hit rate | Rank correlation | t |
|---|---|---|---|
| Model | 0.295 | 0.067 | 1.70 |
| Without liquidity | 0.290 | 0.076 | 1.95 |
| Simple rule | 0.267 | 0.131 | 3.62 |
| Chance | 0.186 | | |

The difference from liquidity is −0.009 (t −0.31). On E001's 163 months, the longer training window ranked slightly worse than E001's (difference −0.016, t −0.73). Neither is supported.

**E003: Chronos-3 base, used without training, on E001's months.** The entry, with the settings, the verdict rules, the expectation and a table of what the model may have seen in its training, was written before any forecast on real data, and the reviewer read the code before the run. No result is reported here.

**The briefing writer.** Two briefings of November 2026 were written, the first with prompt version 1 and the second with version 2, at about $0.20 each. The briefings are kept locally and not committed, because they hold downloaded values.

## Appendix C: Limits and what was not verified

- The first run of E001 scored months in which some classes had no realised return yet. It was corrected, and both runs are in the log, with the same verdicts.
- Bitcoin was chosen with hindsight. The house price index and M2 are used as revised today, not as first published.
- Gold and commodities are monthly averages, which may flatter the simple rule (untested); the house price index is smoothed and cannot be bought; the bond return is approximated from the 10-year yield with a duration of 8.5.
- Holding the model's pick is not a return an investor could have earned: 33.2% a year at 42.1% volatility and a 60.1% maximum drawdown, against 10.8%, 11.1% and 20.6% for holding all six equally (Sharpe 0.75 against 0.82).
- The publication delays the model uses come from memory, not from release calendars.
- Corrections made after a review were checked by the automatic checks only, not reviewed again.
- In the briefings, a script checked that every number appears in the input. That each number is used for the right class and with the right sign was read once by the agent, not checked by a program, and no briefing was written for another month.
- The terms of the French Data Library are not confirmed, so no raw data is in the repository. The licences of the two GitHub actions used in continuous integration are not confirmed either.
- Facts the Pedagogue agent looked up on the web were not checked by anyone.
