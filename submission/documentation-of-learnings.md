# Following the money: global liquidity and asset rotation

**Building a prediction model with AI coding agents: documentation of learnings**

MPMD2.3 Emerging Technologies and AI

Gaurav Sharma · [Matriculation number] · 06-12-2026

Code: https://github.com/ef-cor/following-the-money

---

## 1. Topic, questions and approach

**Topic.** How software is built with AI coding agents today, explored by building one project that way with Claude Code [11]: a model of the central bank money in the system ("liquidity") and its effect on six asset classes (global equities, government bonds, gold, Bitcoin, commodities and real estate). The project has two tiers, and each has its own question.

**Tier 1, the way of building.** How must a codebase, its tools and its rules be set up so that an AI agent can work on a hard question while I keep every decision and can explain the result?

**Tier 2, the problem.** Can a model predict which asset class does best next month from each class's recent trend and from global liquidity, and does liquidity add anything beyond trend? This question is close to impossible to answer well, so a null result was likely from the start and the way of working had to keep it honest.

**Approach, tier 1.** Claude Code wrote nearly all the code. Around it I set up, piece by piece (Appendix A):

- **standing instructions and a knowledge repository** that every agent session reads first: project brief, open questions, decision records, sources with licences, an experiment log and an AI usage log;
- **automatic checks:** formatter, linter and type checker on every file the agent edits, 124 tests, and continuous integration;
- **reviewer agents** that check code and statistical conclusions before a result is recorded;
- **four roles:** I route each idea to an Architect agent (a plan with options) and a Marquee agent (a critique of the plan); the Builder agent builds only after my go-ahead. A Pedagogue agent answers my questions about the code.

**Approach, tier 2.** Free monthly data from 2008 [1–7]. One ridge regression per asset class, with its strength fixed before the run, predicts the class's return next month relative to the average of all six. The test runs month by month, as if live, and uses every figure only from the month it was published. The model is compared with chance, with the rule "last month's best stays best", and with the same model without liquidity. The question, method, pass rule and expectation were written down before each run.

**Scope.** The project was built in two days. A descriptive analysis of growth since 2008 and an LLM that writes a briefing from the results are designed (decisions 0040 and 0041) but not built. The exposé is handed in with this submission, not before the start as the course asks, because no time was left.

**Touchpoints with the lecture:** LLM agents, assessed with the concepts of Part 1 in section 8, and machine learning (a regularised regression tested against baselines).

## 2. What I found

**Tier 1.**

- **Checks that run without my asking are what made the agent's work trustworthy.** Four code reviews by a reviewer agent returned 11 to 14 findings each, among them 8 defects in code or tests. The statistics reviewer found a wrong count and showed that the model's edge comes from one asset class.
- **Criticism before building paid off.** The Marquee found faults in all three plans it reviewed for real work, for example a name clash that would have broken a module, and that 143 of the 163 test months of a pretrained model lie inside that model's training period.
- **Everything that needed me to read as fast as the agent writes failed** (section 7).

**Tier 2.** Experiment E001, 163 months (March 2013 to September 2026):

| | Picked the best class | Rank correlation | t |
|---|---|---|---|
| Model (trend and liquidity) | 27.6% | 0.077 | 1.85 |
| Model without liquidity | 31.9% | 0.066 | 1.47 |
| "Last month's best stays best" | 28.2% | 0.133 | 3.20 |
| Chance | 18.1% | | |

- **Does the model predict the ranking? Inconclusive.** My pass rule was t of 2.0 or more and more hits than the simple rule. It met neither.
- **Does liquidity add anything? Not supported** (difference 0.012, t 0.34).
- **The model's edge over chance comes from Bitcoin.** Before Bitcoin joins in 2019 the model is at chance (18.1% against 20%). Afterwards it picks Bitcoin in 60 of 91 months.
- **Experiment E002** trained the same model from 2004 and scored 210 months. The verdicts did not change (t 1.70; liquidity t −0.31).

This is a null result. It does not show that liquidity leaves prices alone: the test looks one month ahead only and could only have detected a large effect.

## 3. Most important learnings

1. **With a coding agent, my attention is the bottleneck, not the code.** The agent produced more than I could read and decide on, so the way of working has to ration my attention.
2. **Trust comes from checks, not from the agent's word.** My rule for the agent is that it says what was checked, by what, and what was not.
3. **Process needs a limit too.** Briefs for every piece of work and a record for every choice cost more than they gave.
4. **A simple baseline is the real test.** Against chance alone, 27.6% against 18.1% looks like success. Against "last month's best stays best" it is not.
5. **Write the pass rule before the run.** With t at 1.85 it would have been easy to argue for a lower threshold afterwards.

## 4. Solutions tried, and why

| Chosen | Instead of | Because |
|---|---|---|
| Four roles, and I route every step | The agent proposing and building in one step; a critic's verdict that starts the build by itself | I wanted to see options and objections before anything was built |
| One code walkthrough at the end | Explaining each module back; a brief and a review for every piece of work | The code exceeded what I could read as it was written, and briefs slowed development |
| A bar for decision records (38 cut to 19) | A full record for every choice | There were more than 30 records before any analysis code |
| SQLite for the Pedagogue's notes | PostgreSQL, MongoDB, Markdown files | A server for one person's notes is too much; Markdown cannot be searched by query |
| Liquidity and asset rotation, monthly | My first outline: next-day stock forecasts with paper trading | Next-day returns are close to unpredictable, and a few weeks of paper trades show nothing |
| Ridge regression per asset class | Gradient boosting, random forest, a trained neural network | With about 200 months and few liquidity cycles a flexible model would fit noise |
| Free series [1–7] | MSCI ACWI, Yahoo Finance prices, Case-Shiller | Licensed or copyrighted. The cost: gold and commodities are monthly averages, which may flatter the simple rule (untested) |
| More months (E002, from 2004) | Weekly data | Three of the six classes have no free weekly series back to 2008 |
| A pretrained time-series model (Chronos-3), planned, not run | Training a network on my GPU | Too little data to train one |

Each choice has a decision record with its alternatives (Appendix C).

## 5. What mattered most for success

Writing each experiment down before running it, and having a separate reviewer agent check the code and the conclusion before a result was recorded. This is where the two tiers meet. Three things were caught this way:

- **A scoring fault.** The first run scored months in which some classes had no realised return yet. Both runs are in the log, with the same verdicts.
- **The Bitcoin split.** Without the reviewer, only the overall hit rate would have been reported.
- **A wrong count.** "9 of 14 years positive" was 8, because a year summing to exactly zero was counted as positive.

## 6. My contribution

The way of working is my main contribution. I designed the four roles after the levels of data modelling (the idea, the plan, a check before building), set the rule that nothing is built without my go-ahead, and dropped what did not work. On the problem, the topic, the change away from stock forecasting, the target and the idea of more data that led to E002 are mine. The model's design, the code and the wording of the records are Claude Code's.

## 7. Biggest challenge

**Keeping control of a project in which the agent works faster than I can decide and read.**

- **Understanding code I did not write.** The agent first proposed that I explain every module back; I rejected that, because the code already exceeded what I could read. Briefs with an independent review for every piece of work were too expensive. I ended with one walkthrough at the end and the Pedagogue.
- **The first tier took most of the two days.** Its tooling is about 4,700 lines with tests; the model is about 2,200. The price was the second tier's product: the briefing writer was not built.
- **My approval could not be automated.** The agent's own safety rules did not accept an answer on my page as approval of a decision; it asked for my word in the chat.
- **Independent review is limited.** Every role is the same model with different instructions, so the Marquee is not a full second opinion.

## 8. Coding agents as an emerging technology

Seen with the concepts of Part 1, this project is one data point. **Maturity:** as a tool that writes and tests code under automatic checks, the agent worked in a real setting, the upper end of the Technology Readiness scale. As something that steers a project it is not mature: it noted costs but carried out whatever I prioritised. **Hype:** the expectation that an agent "builds the project" did not hold; the work moved from writing code to deciding and understanding. **Diffusion:** the relative advantage (speed) is large, but compatibility with a rule such as "explain every line you hand in" is low.

## 9. What I would change

- Run the smallest complete result of the second tier on the first day, so that each piece of process is tried on real work at once.
- Hand in the exposé first, and name both tiers in it.
- Give the critic's role to a different model, so that its review is more independent.
- Fix the asset classes by a rule set in advance: Bitcoin was chosen in 2026, with its rise known.
- Work out before the run how large an effect the test can detect.

## 10. AI usage

| Tool | Used for |
|---|---|
| Claude Code [11] (Claude Opus 5.5 and Claude Fable 5.2), 5 and 6 December 2026 | Nearly all code and tests; choosing the data sources and reading their terms; the model's design; the wording of decision records and experiment entries; the first draft of this documentation and of the slides |
| Claude Code as Architect, Marquee, Pedagogue and reviewers (Claude Opus 5.5; one helper on Claude Haiku 5.5) | Plans with options, critiques of plans, checks of code and statistics, answers to my questions |

The decisions are mine. Appendix D lists every session.

---

## References

**Data** (downloaded when the model runs; not redistributed)

- [1] Board of Governors of the Federal Reserve System, via FRED (Federal Reserve Bank of St. Louis): `WALCL`, `DEXUSEU`, `DEXJPUS`, `M2SL`, `FEDFUNDS`, `DGS10`. Public domain. https://fred.stlouisfed.org
- [2] European Central Bank, via FRED: `ECBASSETSW`. Copyrighted, used with citation.
- [3] Bank of Japan, via FRED: `JPNASSETS`. Copyrighted, used with citation.
- [4] Coinbase, via FRED: `CBBTCUSD`. Copyrighted, used with citation.
- [5] Federal Housing Finance Agency, via FRED: `HPIPONM226S`. Public domain.
- [6] Kenneth R. French Data Library: Developed 3 Factors (`Mkt-RF`, `RF`). Free download; the library states no terms. https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
- [7] World Bank, Commodity Price Data (the Pink Sheet): gold price and total commodity index. CC BY 4.0. https://www.worldbank.org/en/research/commodity-markets

**Software**

- [8] Python 3.14 (PSF License 2.0); pandas 3.1.2 (BSD-3-Clause); NumPy 2.5.5 (BSD-3-Clause); openpyxl 3.1.5 (MIT); pandas-stubs (BSD-3-Clause).
- [9] uv 0.12.3 (MIT or Apache-2.0); ruff 0.17.6 (MIT); pytest 9.2.0 (MIT); mypy 2.4.1 (MIT).
- [10] SQLite 3.53.1 (public domain), for the Pedagogue's private notes.
- [11] Claude Code 2.1.335 and the models Claude Opus 5.5, Claude Fable 5.2 and Claude Haiku 5.5, Anthropic (proprietary). https://github.com/anthropics/claude-code
- [12] Obsidian (proprietary, free to use), for reading the decision records. https://obsidian.md

All dates of access are 5 December 2026. The full list, with identifiers, first dates and the terms of each source, is `knowledge/sources.md` in the repository.

**Course material**

- [13] Lecture MPMD2.3 Emerging Technologies and AI, for the concepts used in section 8.

---

## Appendix A: The way of working (tier 1)

Everything here is in the repository, and each piece has a decision record that says why it is there.

| Piece | Where | What it does |
|---|---|---|
| Standing instructions | `CLAUDE.md` | The rules every agent session starts from: the course's rules, the roles, the procedures, the commands, the layout |
| Knowledge repository | `knowledge/` | Project brief, open questions, decision records, sources with licences, experiment log, AI usage log |
| Skills | `.claude/skills/` | Four fixed procedures the agent follows: record a decision, register a source before using it, write an experiment down before running it, log the session's AI usage |
| Hooks | `.claude/hooks/` | Run by the tool, not by the agent: format, lint and type-check every Python file after an edit; remind the agent of uncommitted work; pass my answers from the page to the agent |
| Reviewer agents | `.claude/agents/` | `analysis-reviewer` checks the statistics before a result is recorded; `code-reviewer` checks finished work against its description |
| Roles | `.claude/agents/`, `tools/roles.py` | Architect (plan with options), Marquee (critique and verdict), Pedagogue (answers my questions and keeps notes) |
| Role pages | `tools/` | A local web page per role: I route ideas, pick between the Architect's options, reply to the Marquee's objections, and ask the Pedagogue |
| Automatic checks | `tests/`, `.github/workflows/ci.yml` | 124 tests; lint, format check, type check and tests on every push |

**How an idea moves.** I write it on my page. I send it to the Architect, who returns a plan with decision points and a recommendation for each. I pick, and send the plan to the Marquee, who returns objections and a verdict (GO, GO WITH CONDITIONS or NO-GO). I agree or disagree with each objection. Only my go-ahead lets the Builder start.

**The three plans the Marquee reviewed for real work**

| Plan | Verdict | Examples of what it found |
|---|---|---|
| A page that reports E001 to business readers | GO WITH CONDITIONS | The overall hit rate would hide that the model is at chance before Bitcoin joins; a module name that clashed with an existing function |
| E002, more data | GO WITH CONDITIONS | Nine objections, all accepted: among them that the reviewer must read the code before the run, not after, and how a pass would have to be reported |
| E003, a pretrained forecaster (planned) | GO WITH CONDITIONS | 143 of the 163 test months lie inside the pretrained model's training period, so it can only be a comparison |

## Appendix B: Results (tier 2)

Full entries, with the method written before each run, are in `knowledge/experiments.md`. A page for business readers is `results/e001_report.html`.

**Measures.** Hit rate: how often the class predicted best was the best. Rank correlation (IC): the monthly Spearman correlation between predicted and realised relative returns, averaged; t = mean / (standard deviation / √n).

**The model's settings.** Ridge strength (alpha) 50, fixed before the run and not tuned. Inputs: each class's own return over 1, 3 and 12 months, and five liquidity inputs used one month late. The first prediction is made once 60 months are available; a class takes part once it has 36 months of its own.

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

## Appendix C: Decision records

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

## Appendix D: AI usage by session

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

## Appendix E: What was not verified

- The publication delays the model uses come from memory, not from release calendars.
- Corrections made after a review were checked by the automatic checks only, not reviewed again.
- The terms of the French Data Library are not confirmed, so no raw data is in the repository.
- The licences of the two GitHub actions used in continuous integration are not confirmed.
- Facts the Pedagogue agent looked up on the web were not checked by anyone.

## Appendix F: Code

The repository is handed in with this documentation. `README.md` describes its layout: `following_money/` (the model), `tests/`, `results/`, `knowledge/` (brief, decisions, sources, experiment log, AI usage log) and `tools/` (the pages for the roles).
