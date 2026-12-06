# Decision records

One short file per decision that meets the bar of [0033](0033-how-decisions-are-recorded.md), numbered in order; smaller choices get one line in [minor-decisions.md](minor-decisions.md). The course documentation must give a reason for every non-obvious choice ("X instead of Y because Z"); these records are where those reasons are kept.

The live index is [index.base](index.base): open it in Obsidian to see the records by status, topic and who proposed them (why Obsidian: one line in [minor-decisions.md](minor-decisions.md)). The table below is the same list for GitHub, the agent and the tests.

## Changing a record

A change of direction is a new record; the old one's status becomes `superseded by NNNN`. When a newer decision makes a statement in an older record untrue, the older record is corrected and gets one line at the end, starting "Updated on YYYY-MM-DD:", that says what changed and why; a later correction adds to that line. Changes for browsing, such as links and front matter, need no note. What a record decided and the reasons given at the time are not rewritten ([0033](0033-how-decisions-are-recorded.md)).

## Front matter

Every record starts with these four properties, which the live index reads.

- `status`:
  - `proposed`: suggested, not yet agreed by the author.
  - `accepted`: agreed by the author.
  - `rejected`: suggested and turned down by the author. The alternative and the reason stay on file, in the record or in the record it was merged into.
  - `superseded by NNNN`: replaced by a later record.
- `date`: the day of the decision, as YYYY-MM-DD.
- `proposer`: whose idea it was: `author`, `architect` (from the Architect's plan, [0036](0036-work-moves-through-four-roles-and-the-author-routes-every-step.md)) or `Claude Code`. Only the author accepts or rejects.
- `topic`:
  - `project`: what the project is about and what it produces.
  - `analysis`: the data, the methods and the model.
  - `tools`: the language, libraries and development tools.
  - `process`: how the work is done: agent tooling, checks, reviews, the attention list, the records themselves.
  - `repository`: what is committed, the history, hosting and the submission.

## Links

When a record names another, it links to it with a relative Markdown link: `[0017](0017-files-only-the-author-reads-are-not-committed.md)`. No `[[wikilinks]]`: GitHub does not show them as links. A test checks that every link in `knowledge/` points at a file that exists.

## Index

| No. | Decision | Status |
|---|---|---|
| [0001](0001-topic-liquidity-and-asset-rotation.md) | Topic is global liquidity and asset rotation, not daily stock forecasting | accepted |
| [0006](0006-default-starting-date-2008.md) | The default starting date is 2008 | accepted |
| [0007](0007-six-asset-classes.md) | Six asset classes are tracked | accepted |
| [0008](0008-briefing-writer-is-the-central-product.md) | An LLM-written briefing is the central feature of the product | accepted |
| [0009](0009-scaffold-ai-tooling-up-front.md) | Scaffold the AI tooling up front | accepted |
| [0010](0010-python-with-uv-ruff-and-pytest.md) | Python, with uv, ruff and pytest | accepted |
| [0017](0017-files-only-the-author-reads-are-not-committed.md) | Files written for the author to read are not committed | accepted |
| [0023](0023-the-agent-commits-its-own-finished-work.md) | The agent commits its own finished work | accepted |
| [0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md) | A model that predicts the flow of money is at the heart of the project | accepted |
| [0027](0027-no-briefs-one-walkthrough-at-the-end.md) | No briefs per piece of work; one walkthrough of the project at the end | accepted |
| [0028](0028-reviews-run-on-results-and-once-at-the-end.md) | Without briefs, reviews run on results and once at the end | accepted |
| [0029](0029-the-attention-list-is-a-local-interactive-web-page.md) | The attention list is a local, interactive web page | accepted |
| [0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md) | The model predicts which asset classes should do well and where the money should flow; the briefing uses its predictions | accepted |
| [0033](0033-how-decisions-are-recorded.md) | How decisions are recorded: a full record only for decisions that matter, one line for the rest, corrected in place | accepted |
| [0034](0034-free-monthly-data-for-the-assets-and-liquidity-not-committed.md) | Free monthly series for the six asset classes and for liquidity, downloaded on demand and not committed | accepted |
| [0035](0035-the-core-model-ridge-per-asset-on-trend-and-liquidity-tested-walk-forward.md) | The core model: a ridge regression per asset class on trend and liquidity, tested month by month against simple baselines | accepted |
| [0036](0036-work-moves-through-four-roles-and-the-author-routes-every-step.md) | Work moves through four roles (author, Architect, Marquee, Pedagogue), and the author routes every step | accepted |
| [0037](0037-the-page-runs-the-roles-as-headless-claude-code.md) | The attention page runs the roles as Claude Code without a chat window | accepted |
| [0038](0038-each-role-has-its-own-page-the-architect-offers-options-and-the-marquee-discusses.md) | Each role has its own page; the Architect offers options to pick, and the Marquee discusses its objections | accepted |
| [0039](0039-more-data-from-more-months-not-weeks-e002-trains-from-2004.md) | More data from more months, not weeks: experiment E002 trains from 2004 | accepted |
| [0040](0040-the-source-of-growth-is-measured-as-each-asset-class-against-the-money-supply.md) | The source of growth is measured as each asset class against the money supply | accepted |
| [0041](0041-the-briefing-takes-its-causes-from-dated-central-bank-announcements-and-covers-each-refresh-and-the-whole-period.md) | The briefing takes its causes from dated central bank announcements, and covers each refresh and the whole period | accepted |
| [0042](0042-the-case-study-has-two-tiers-the-way-of-building-with-ai-first-the-liquidity-model-second.md) | The case study has two tiers: how a codebase is built with AI tools first, the liquidity model second | accepted |
| [0043](0043-the-briefing-is-written-by-claude-through-claude-code-with-policy-decisions-from-fred-as-evidence.md) | The briefing is written by Claude Opus 5.5 through Claude Code, with policy decisions read from FRED as its evidence | accepted |

## Removed numbers

On 2026-12-06 these records were merged into the record that stays on their subject, or folded into one line each ([0033](0033-how-decisions-are-recorded.md)). Their numbers are never reused, so an old number in a commit message or in the AI usage log still means one thing. Git keeps the old files.

| No. | Old title | Where it went |
|---|---|---|
| 0002 | The AI-first codebase is the main demonstration; the predictive model is optional | merged into [0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md) |
| 0003 | Keep decision records and the AI usage log in the repo from the first day | merged into [0033](0033-how-decisions-are-recorded.md) |
| 0004 | Add AI tooling one piece at a time, each with a decision record | merged into [0009](0009-scaffold-ai-tooling-up-front.md) |
| 0005 | The author explains each module back before it is kept | merged into [0027](0027-no-briefs-one-walkthrough-at-the-end.md) |
| 0011 | The initial set of agent tooling | merged into [0009](0009-scaffold-ai-tooling-up-front.md) |
| 0012 | The author relies on briefs and independent verification, not on reading every line | merged into [0027](0027-no-briefs-one-walkthrough-at-the-end.md) and [0028](0028-reviews-run-on-results-and-once-at-the-end.md) |
| 0013 | The verification pipeline: brief, independent review, machine checks, attention list | merged into [0027](0027-no-briefs-one-walkthrough-at-the-end.md), with parts in [0028](0028-reviews-run-on-results-and-once-at-the-end.md) and [0029](0029-the-attention-list-is-a-local-interactive-web-page.md) |
| 0014 | A Stop hook reminds the agent to propose commits | merged into [0023](0023-the-agent-commits-its-own-finished-work.md) |
| 0015 | The author reads the code, with the briefs as a guide | merged into [0027](0027-no-briefs-one-walkthrough-at-the-end.md) |
| 0016 | mypy in strict mode as the type checker | merged into [0010](0010-python-with-uv-ruff-and-pytest.md) |
| 0018 | History rewritten to remove the author's files | one line in [minor-decisions.md](minor-decisions.md) |
| 0019 | The reviewer subagents run on Claude Opus 5.5 at extra-high effort | merged into [0028](0028-reviews-run-on-results-and-once-at-the-end.md) |
| 0020 | The repository goes on GitHub | one line in [minor-decisions.md](minor-decisions.md) |
| 0021 | When a newer decision makes an older record out of date, the author decides what happens to it | one line in [minor-decisions.md](minor-decisions.md); the rule that replaced it is in [0033](0033-how-decisions-are-recorded.md) |
| 0022 | The exposé goes with the code submission | one line in [minor-decisions.md](minor-decisions.md) |
| 0024 | The project keeps the name "Following the money" | one line in [minor-decisions.md](minor-decisions.md) |
| 0025 | The attention list gets answer lines now; a web page for it waits until after the submission | merged into [0029](0029-the-attention-list-is-a-local-interactive-web-page.md) |
| 0030 | A record is corrected when it is superseded or its facts change; changes for browsing need no note | merged into [0033](0033-how-decisions-are-recorded.md) |
| 0031 | The knowledge repo is read in Obsidian, with front matter, links and a live index of the decisions | one line in [minor-decisions.md](minor-decisions.md) |

## Template

```markdown
---
status: proposed
date: YYYY-MM-DD
proposer: author | architect | Claude Code
topic: project | analysis | tools | process | repository
---
# NNNN: Title stating the decision

- Decided by: author | proposed by Claude Code; accepted or rejected by the author on YYYY-MM-DD

## Context

What situation made a decision necessary. Link every record named, like [0017](0017-files-only-the-author-reads-are-not-committed.md).

## Decision

What was chosen.

## Alternatives and why they were dropped

Each alternative with the reason it lost, and whose reason it is.

## Consequences

What this makes easier, harder or necessary.
```
