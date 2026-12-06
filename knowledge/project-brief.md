# Project brief

Working title: **Following the money: global liquidity and asset rotation**

Status: draft, 2026-12-05. This also serves as the draft of the half-page exposé the course requires.

## Question

Starting from 2008, how did the amount of money in the system and the value of the major asset classes grow, how much of each asset class's growth came from money creation and how much from investors moving into it, and how do the asset classes move relative to one another (for example gold against equities) when one of them changes? And can a model predict where money flows next from real-world conditions, such as the amount of liquidity and how it is distributed?

## Product

A briefing writer: after each data refresh, an LLM receives the computed numbers and writes a short briefing that explains what happened and why, and reports what the prediction model expects (decisions [0008](decisions/0008-briefing-writer-is-the-central-product.md) and [0032](decisions/0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md)). The analysis and the model below feed it.

The prediction model in step 6 is the heart of the project (decision [0026](decisions/0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md)). The briefing stays the product and uses the model's predictions (decision [0032](decisions/0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md)).

## Approach

1. **Snapshot.** Record the level of liquidity and the value of each asset class at the starting date. The default is 2008 (decision [0006](decisions/0006-default-starting-date-2008.md)); the date is a parameter, so the analysis can be repeated from other dates.
2. **Growth.** Follow both from that date onward on a common scale (starting value = 100).
3. **Source of growth.** For each asset class, separate the growth that matches the growth of the money supply ("money printing") from the remainder, and compare the remainder with investor flow data where such data exists ("more people investing"). The method: each asset class as a ratio to the money supply (decision [0040](decisions/0040-the-source-of-growth-is-measured-as-each-asset-class-against-the-money-supply.md)).
4. **Cross-asset reaction.** Measure how the asset classes move relative to each other over the period, and whether a change in one tends to be followed by a change in another.
5. **Briefing.** Pass the results of steps 1 to 4 and the model's predictions from step 6, together with evidence for causes, to the LLM and publish what it writes. The evidence comes from dated central bank decisions, and each briefing covers the latest month and the whole period (decision [0041](decisions/0041-the-briefing-takes-its-causes-from-dated-central-bank-announcements-and-covers-each-refresh-and-the-whole-period.md)). The LLM is Claude Opus 5.5, called through Claude Code, and the decisions are the Fed's and the ECB's policy-rate changes read from FRED (decision [0043](decisions/0043-the-briefing-is-written-by-claude-through-claude-code-with-policy-decisions-from-fred-as-evidence.md)).
6. **Prediction.** Build a model that predicts the flow of money between the asset classes from real-world conditions, such as the amount of liquidity and how it is distributed (decision [0026](decisions/0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md)). This is the heart of the project. It predicts which asset classes are expected to do well, from their historic trends, and where the money should flow (decision [0032](decisions/0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md)). Its horizon, inputs and test are open question 12.

The asset classes are global equities, government bonds, gold, Bitcoin, commodities and real estate (decision [0007](decisions/0007-six-asset-classes.md)).

## What the project demonstrates

The case study has two tiers (decision [0042](decisions/0042-the-case-study-has-two-tiers-the-way-of-building-with-ai-first-the-liquidity-model-second.md)). The first is how an AI engineer works: a codebase where a coding agent does most of the implementation, steered by standing instructions, a knowledge repo, decision records and automated checks, with a list of what needs the author. The author reads the code, guided by one walkthrough of the whole codebase written at the end (decision [0027](decisions/0027-no-briefs-one-walkthrough-at-the-end.md)). The second tier is the problem that way of working is tried on, with the prediction model at its heart (decision [0026](decisions/0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md)).

## Known limits

- Money does not literally move from one asset to another: every sale has a buyer, so the cash stays in the system and the price changes. What can be measured is relative performance, money supply and fund flows. The project uses these as proxies and says so.
- Liquidity measures and asset prices both rise over time, so they correlate strongly in levels for that reason alone. The analysis has to work with changes or ratios, not raw levels.
- There have been only a handful of independent liquidity cycles since 2008. Any pattern found rests on few examples, and the prediction model has few independent examples to learn from and to be tested on.
- The data shows what happened, not why. An LLM asked for a cause will give a plausible one whether or not it is true, so the briefing may only state causes that the supplied evidence supports.

## Touchpoints with the lecture

- **Certain:** AI coding agents, used throughout and assessed with the concepts from Part 1 (Hype Cycle, Technology Readiness Level, diffusion); a machine learning model that predicts the flows (step 6); a large language model inside the product, with a versioned system prompt and tests of its output.
- **Built with the briefing writer:** a simple retrieval step that picks the dated policy decisions for the period a briefing covers ([0041](decisions/0041-the-briefing-takes-its-causes-from-dated-central-bank-announcements-and-covers-each-refresh-and-the-whole-period.md), [0043](decisions/0043-the-briefing-is-written-by-claude-through-claude-code-with-policy-decisions-from-fred-as-evidence.md)). It selects by date, not by meaning: the collection is small enough to need no search index. A scheduled cloud job is out of scope for now ([minor-decisions.md](decisions/minor-decisions.md)).
