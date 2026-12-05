---
name: experiment
description: Run an analysis or model experiment with its expectation written down before the result is seen. Use for any run whose outcome will be reported as a finding, such as a correlation, a comparison between asset classes, a backtest or an evaluation of the briefing.
---

# Run an experiment

Results are only credible if the method was fixed before the outcome was known. Changing the method after seeing a disappointing number, and reporting only the version that worked, is the main way analyses of market data fool their authors.

1. **Before running anything**, add an entry to `knowledge/experiments.md` with the next number and these fields filled in: question, method (data, period, exact calculation), and what result would count as support and what would count as no support.
2. Run it.
3. Fill in the result with the actual numbers and a one-line verdict: supported, not supported, or inconclusive. A null result is a result; record it the same way.
4. If the method had to change after the first run, do not edit the original entry. Add a new entry that says what changed and why, and keep both.
5. Have the `analysis-reviewer` subagent check the code and the conclusion before the verdict is used anywhere else.
6. If the result changes what the project should do next, record that with the `decision` skill.
