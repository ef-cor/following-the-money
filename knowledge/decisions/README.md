# Decision records

One short file per decision, numbered in order. The course documentation must give a reason for every non-obvious choice ("X instead of Y because Z"); these records are where those reasons are kept.

The live index is [index.base](index.base): open it in Obsidian to see the records by status, topic and who proposed them ([0031](0031-the-knowledge-repo-is-read-in-obsidian-with-a-live-index.md)). The table below is the same list for GitHub, the agent and the tests.

## Changing a record

A change of direction is a new record; the old one's status becomes `superseded by NNNN`. When a newer decision makes a statement in an older record untrue, the older record is corrected and gets one line at the end, starting "Updated on YYYY-MM-DD:", that says what changed and why; a later correction adds to that line. Changes for browsing, such as links and front matter, need no note. What a record decided and the reasons given at the time are not rewritten ([0030](0030-records-are-corrected-when-superseded-or-out-of-date.md)).

## Front matter

Every record starts with these four properties, which the live index reads.

- `status`:
  - `proposed`: suggested, not yet agreed by the author.
  - `accepted`: agreed by the author.
  - `rejected`: suggested and turned down by the author. The record is kept so the alternative and the reason stay on file.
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
| [0021](0021-out-of-date-statements-in-older-records-go-to-the-author.md) | When a newer decision makes an older record out of date, the author decides what happens to it | superseded by 0030 |
| [0022](0022-the-expose-goes-with-the-code-submission.md) | The exposé goes with the code submission | accepted |
| [0023](0023-the-agent-commits-its-own-finished-work.md) | The agent commits its own finished work | accepted |
| [0024](0024-the-project-keeps-the-name-following-the-money.md) | The project keeps the name "Following the money" | accepted |
| [0025](0025-answer-lines-in-the-attention-list-now-a-web-page-later.md) | The attention list gets answer lines now; a web page for it waits until after the submission | rejected |
| [0026](0026-a-model-that-predicts-the-flow-of-money-is-at-the-heart.md) | A model that predicts the flow of money is at the heart of the project | accepted |
| [0027](0027-no-briefs-one-walkthrough-at-the-end.md) | No briefs per piece of work; one walkthrough of the project at the end | accepted |
| [0028](0028-reviews-run-on-results-and-once-at-the-end.md) | Without briefs, reviews run on results and once at the end | accepted |
| [0029](0029-the-attention-list-is-a-local-interactive-web-page.md) | The attention list is a local, interactive web page | accepted |
| [0030](0030-records-are-corrected-when-superseded-or-out-of-date.md) | A record is corrected when it is superseded or its facts change; changes for browsing need no note | accepted |
| [0031](0031-the-knowledge-repo-is-read-in-obsidian-with-a-live-index.md) | The knowledge repo is read in Obsidian, with front matter, links and a live index of the decisions | accepted |
| [0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md) | The model predicts which asset classes should do well and where the money should flow; the briefing uses its predictions | accepted |
| [0033](0033-a-full-record-only-for-decisions-that-matter.md) | A full record only for decisions that matter; smaller choices get one line | proposed |
| [0034](0034-free-monthly-data-for-the-assets-and-liquidity-not-committed.md) | Free monthly series for the six asset classes and for liquidity, downloaded on demand and not committed | proposed |
| [0035](0035-the-core-model-ridge-per-asset-on-trend-and-liquidity-tested-walk-forward.md) | The core model: a ridge regression per asset class on trend and liquidity, tested month by month against simple baselines | proposed |
| [0036](0036-work-moves-through-four-roles-and-the-author-routes-every-step.md) | Work moves through four roles (author, Architect, Marquee, Pedagogue), and the author routes every step | accepted |
| [0037](0037-the-page-runs-the-roles-as-headless-claude-code.md) | The attention page runs the roles as Claude Code without a chat window | proposed |
| [0038](0038-each-role-has-its-own-page-the-architect-offers-options-and-the-marquee-discusses.md) | Each role has its own page; the Architect offers options to pick, and the Marquee discusses its objections | proposed |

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
