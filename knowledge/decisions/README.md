# Decision records

One short file per decision, numbered in order. The course documentation must give a reason for every non-obvious choice ("X instead of Y because Z"); these records are where those reasons are kept.

A record is never rewritten after it is accepted. If a decision changes, write a new record and set the old one's status to `superseded by NNNN`. If a newer decision makes a statement in an older record untrue without replacing it, the older record is left alone and the difference goes on the author's attention list; the author decides what happens to it (decision 0021).

## Status values

- `proposed`: suggested, not yet agreed by the author.
- `accepted`: agreed by the author.
- `rejected`: suggested and turned down by the author. The record is kept so the alternative and the reason stay on file.
- `superseded by NNNN`: replaced by a later record.

## Index

| No. | Decision | Status |
|---|---|---|
| [0001](0001-topic-liquidity-and-asset-rotation.md) | Topic is global liquidity and asset rotation, not daily stock forecasting | accepted |
| [0002](0002-ai-first-codebase-is-the-demonstration.md) | The AI-first codebase is the main demonstration; the predictive model is optional | superseded by 0026 |
| [0003](0003-keep-decisions-and-ai-usage-in-the-repo.md) | Keep decision records and the AI usage log in the repo from the first day | accepted |
| [0004](0004-add-ai-tooling-one-piece-at-a-time.md) | Add AI tooling one piece at a time, each with a decision record | rejected |
| [0005](0005-explain-back-before-code-is-kept.md) | The author explains each module back before it is kept | rejected |
| [0006](0006-default-starting-date-2008.md) | The default starting date is 2008 | accepted |
| [0007](0007-six-asset-classes.md) | Six asset classes are tracked | accepted |
| [0008](0008-briefing-writer-is-the-central-product.md) | An LLM-written briefing is the central feature of the product | accepted |
| [0009](0009-scaffold-ai-tooling-up-front.md) | Scaffold the AI tooling up front | accepted |
| [0010](0010-python-with-uv-ruff-and-pytest.md) | Python, with uv, ruff and pytest | accepted |
| [0011](0011-initial-agent-tooling.md) | The initial set of agent tooling | accepted |
| [0012](0012-briefs-and-independent-verification-not-line-by-line-reading.md) | The author relies on briefs and independent verification, not on reading every line | superseded by 0015 |
| [0013](0013-verification-pipeline.md) | The verification pipeline: brief, independent review, machine checks, attention list | superseded by 0027 |
| [0014](0014-stop-hook-reminds-agent-to-propose-commits.md) | A Stop hook reminds the agent to propose commits | superseded by 0023 |
| [0015](0015-the-author-reads-the-code-with-briefs-as-a-guide.md) | The author reads the code, with the briefs as a guide | superseded by 0027 |
| [0016](0016-mypy-in-strict-mode-as-the-type-checker.md) | mypy in strict mode as the type checker | accepted |
| [0017](0017-files-only-the-author-reads-are-not-committed.md) | Files written for the author to read are not committed | accepted |
| [0018](0018-history-rewritten-to-remove-the-authors-files.md) | History rewritten to remove the author's files | accepted |
| [0019](0019-reviewers-run-on-claude-opus-5-5-at-extra-high-effort.md) | The reviewer subagents run on Claude Opus 5.5 at extra-high effort | accepted |
| [0020](0020-the-repository-goes-on-github.md) | The repository goes on GitHub | accepted |
| [0021](0021-out-of-date-statements-in-older-records-go-to-the-author.md) | When a newer decision makes an older record out of date, the author decides what happens to it | accepted |
| [0022](0022-the-expose-goes-with-the-code-submission.md) | The exposé goes with the code submission | accepted |
| [0023](0023-the-agent-commits-its-own-finished-work.md) | The agent commits its own finished work | accepted |
| [0024](0024-the-project-keeps-the-name-following-the-money.md) | The project keeps the name "Following the money" | accepted |
| [0025](0025-answer-lines-in-the-attention-list-now-a-web-page-later.md) | The attention list gets answer lines now; a web page for it waits until after the submission | rejected |
| [0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md) | A model that predicts the flow of money is at the heart of the project | accepted |
| [0027](0027-no-briefs-one-walkthrough-at-the-end.md) | No briefs per piece of work; one walkthrough of the project at the end | accepted |
| [0028](0028-reviews-run-on-results-and-once-at-the-end.md) | Without briefs, reviews run on results and once at the end | proposed |
| [0029](0029-the-attention-list-is-a-local-interactive-web-page.md) | The attention list is a local, interactive web page | accepted |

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
