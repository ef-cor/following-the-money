---
status: accepted
date: 2026-12-05
proposer: Claude Code
topic: process
---
# 0028: Without briefs, reviews run on results and once at the end

- Decided by: proposed by Claude Code; accepted by the author on 2026-12-05

## Context

Decision [0027](0027-no-briefs-one-walkthrough-at-the-end.md) drops the brief for each piece of work. Until now the `code-reviewer` subagent reviewed each piece against its brief. The author did not say whether reviews continue. On Claude Opus 5.5 at extra-high effort (decision [0019](0019-reviewers-run-on-claude-opus-5-5-at-extra-high-effort.md)), the last two reviews used about 97,000 and 137,000 tokens and took about 5 and 9 minutes. The four reviews so far each found 11 to 14 problems, among them real defects in code and tests.

## Decision

- The `analysis-reviewer` subagent checks every piece of code that produces a result the case study will report, such as a finding or a test of the model, before the result is recorded. It only reads, and it checks for the statistical mistakes this project is most exposed to.
- The `code-reviewer` subagent runs once at the end, on the whole codebase, together with the walkthrough.
- There is no routine review of tooling or data-loading code in between; the machine checks cover it.

## Alternatives and why they were dropped

All reasons are Claude Code's.

- **No reviews at all.** The cheapest, but no result the case study reports would get a second look, and the reviews so far found defects the writing agent had missed.
- **Review every piece of work as before, without the brief.** The most thorough, but also the cost and delay the author objected to.

## Consequences

- Problems in tooling and data-loading code may only be found at the end.
- The `code-reviewer` instructions now review against a description of the work (the request, or the walkthrough) instead of a brief.

Updated on 2026-12-05: a plan can now also be reviewed before it is built, by the Marquee, when the author sends it there ([0036](0036-work-moves-through-four-roles-and-the-author-routes-every-step.md)). The reviews of results and the review at the end stay as decided here.
