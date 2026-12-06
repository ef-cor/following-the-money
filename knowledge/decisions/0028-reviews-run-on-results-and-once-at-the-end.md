---
status: accepted
date: 2026-12-05
proposer: Claude Code
topic: process
---
# 0028: Without briefs, reviews run on results and once at the end

- Decided by: proposed by Claude Code; accepted by the author on 2026-12-05

## Context

Decision [0027](0027-no-briefs-one-walkthrough-at-the-end.md) drops the brief for each piece of work. Until now the `code-reviewer` subagent reviewed each piece against its brief. The author did not say whether reviews continue. On Claude Opus 5.5 at extra-high effort (decision 0019, merged into this record below), the last two reviews used about 97,000 and 137,000 tokens and took about 5 and 9 minutes. The four reviews so far each found 11 to 14 problems, among them real defects in code and tests.

## Decision

- The `analysis-reviewer` subagent checks every piece of code that produces a result the case study will report, such as a finding or a test of the model, before the result is recorded. It only reads, and it checks for the statistical mistakes this project is most exposed to.
- The `code-reviewer` subagent runs once at the end, on the whole codebase, together with the walkthrough.
- There is no routine review of tooling or data-loading code in between; the machine checks cover it.

## Alternatives and why they were dropped

All reasons are Claude Code's.

- **No reviews at all.** The cheapest, but no result the case study reports would get a second look, and the reviews so far found defects the writing agent had missed.
- **Review every piece of work as before, without the brief.** The most thorough, but also the cost and delay the author objected to.

Why there are both machine checks and an independent reviewer, from the earlier pipeline (merged into this record on 2026-12-06):

- **Tests only, no review (was 0013).** Dropped by Claude Code: the agent that writes the code also writes the tests, so a misunderstanding of the task shows up in both and the tests pass.
- **Review only, no machine checks (was 0013).** Dropped by Claude Code: a reviewer of the same model family can share the writer's blind spots; checks that run the code do not.
- **Rely on the writing agent's own account of its work (was 0012).** Not acceptable to the author, who asked for a second agent to check the work. Claude Code adds: the agent that wrote the code describes what it intended, so its account cannot reveal where the code differs from the intention.

## The reviewers' model (was 0019)

The author fixed both reviewer subagents at Claude Opus 5.5 (`claude-opus-5-5`) with effort `xhigh`, whatever model the writing session uses: the author planned cheaper models for the writing, and a cheaper writer would otherwise bring a cheaper reviewer, weakening the part of a review most likely to find defects, running the code on cases the writer had not tried. Alternatives, with Claude Code's reasons:

- **The alias `opus` instead of the exact version.** The alias moves to each new Opus release, so the reviewer could change without anyone deciding it, while the author asked for a fixed model.
- **Pin only `code-reviewer`.** `analysis-reviewer` checks the reasoning behind every reported result, where a weak review costs at least as much.

When the writing session also runs on Opus 5.5, writer and reviewer are the same model, and their independence rests on the reviewer's separate context and instructions. A model or effort passed when a reviewer is started overrides the pin for that run, so `CLAUDE.md` says to pass neither; so do the environment variables `CLAUDE_CODE_EFFORT_LEVEL` and `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` and an installed mod's `agent.spawn` hook (Claude Code documentation on subagents, https://code.claude.com/docs/en/sub-agents.md). When Opus 5.5 is retired, the reviewers stay on it until the lines in `.claude/agents/` are changed.

## Consequences

- Problems in tooling and data-loading code may only be found at the end.
- The `code-reviewer` instructions now review against a description of the work (the request, or the walkthrough) instead of a brief.

Updated on 2026-12-05: a plan can now also be reviewed before it is built, by the Marquee, when the author sends it there ([0036](0036-work-moves-through-four-roles-and-the-author-routes-every-step.md)). The reviews of results and the review at the end stay as decided here. On 2026-12-06, record 0019 and the review parts of 0012 and 0013 were merged into this one ([0033](0033-how-decisions-are-recorded.md)).
