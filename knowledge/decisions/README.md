# Decision records

One short file per decision, numbered in order. The course documentation must give a reason for every non-obvious choice ("X instead of Y because Z"); these records are where those reasons are kept.

A record is never rewritten after it is accepted. If a decision changes, write a new record and set the old one's status to `superseded by NNNN`.

## Status values

- `proposed`: suggested, not yet agreed by the author.
- `accepted`: agreed by the author.
- `rejected`: suggested and turned down by the author. The record is kept so the alternative and the reason stay on file.
- `superseded by NNNN`: replaced by a later record.

## Index

| No. | Decision | Status |
|---|---|---|
| [0001](0001-topic-liquidity-and-asset-rotation.md) | Topic is global liquidity and asset rotation, not daily stock forecasting | accepted |
| [0002](0002-ai-first-codebase-is-the-demonstration.md) | The AI-first codebase is the main demonstration; the predictive model is optional | accepted |
| [0003](0003-keep-decisions-and-ai-usage-in-the-repo.md) | Keep decision records and the AI usage log in the repo from the first day | accepted |
| [0004](0004-add-ai-tooling-one-piece-at-a-time.md) | Add AI tooling one piece at a time, each with a decision record | rejected |
| [0005](0005-explain-back-before-code-is-kept.md) | The author explains each module back before it is kept | rejected |
| [0006](0006-default-starting-date-2008.md) | The default starting date is 2008 | accepted |
| [0007](0007-six-asset-classes.md) | Six asset classes are tracked | accepted |
| [0008](0008-briefing-writer-is-the-central-product.md) | An LLM-written briefing is the central feature of the product | accepted |
| [0009](0009-scaffold-ai-tooling-up-front.md) | Scaffold the AI tooling up front | accepted |

## Template

```markdown
# NNNN: Title stating the decision

- Date: YYYY-MM-DD
- Status: proposed | accepted | rejected | superseded by NNNN
- Decided by: author | proposed by Claude Code

## Context

What situation made a decision necessary.

## Decision

What was chosen.

## Alternatives and why they were dropped

Each alternative with the reason it lost.

## Consequences

What this makes easier, harder or necessary.
```
