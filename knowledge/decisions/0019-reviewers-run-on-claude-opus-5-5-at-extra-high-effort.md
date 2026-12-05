---
status: accepted
date: 2026-12-05
proposer: author
topic: process
---
# 0019: The reviewer subagents run on Claude Opus 5.5 at extra-high effort

- Decided by: author, who chose the model and the effort. Applying it to both reviewer subagents, not only `code-reviewer`, is Claude Code's reading of the author's request; the author asked for the model to be fixed, so the exact version is pinned.

## Context

The two reviewer subagents, `code-reviewer` and `analysis-reviewer`, had no model setting, so they ran on whatever model the writing session used. The author plans to use cheaper models for the writing from here on, and a cheaper writer would then bring a cheaper reviewer with it. The reviews so far found defects in code and tests by running them on cases the writing agent had not tried, which is the part most likely to weaken with a weaker model. The attention list raised this and the author answered it.

## Decision

Both reviewer subagents run on Claude Opus 5.5 (`claude-opus-5-5`) at effort `xhigh`, whatever model the writing session uses. Two lines at the top of each file in `.claude/agents/` set this: `model: claude-opus-5-5` and `effort: xhigh`.

## Alternatives and why they were dropped

- **Leave the reviewers on the session's model.** Dropped by the author: a cheaper writer would mean a cheaper reviewer.
- **The alias `opus` instead of the exact version.** Dropped by Claude Code: the alias moves to each new Opus release, so the reviewer could change without anyone deciding it, while the author asked for the model to be fixed.
- **Pin only `code-reviewer`.** Dropped by Claude Code: `analysis-reviewer` checks the reasoning behind every reported result, where a weak review costs at least as much.

## Consequences

- Each review costs more and takes longer than one on a cheaper model.
- When the writing session also runs on Opus 5.5, as the session that made this change did, writer and reviewer are the same model. Their independence then rests on the reviewer's separate context and instructions, not on a different model.
- Four things override these two lines, according to the Claude Code documentation on subagents (https://code.claude.com/docs/en/sub-agents.md):
  - a model or effort passed when a reviewer is started, for that run;
  - the environment variable `CLAUDE_CODE_EFFORT_LEVEL`, for the effort;
  - the environment variable `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, which makes Claude Code ignore the `model` line;
  - an installed mod whose `agent.spawn` hook sets a model.

  `CLAUDE.md` therefore says to pass neither a model nor an effort. The project's settings set none of the other three; a user's own environment or installed mods could.
- When Opus 5.5 is retired or replaced, the reviewers stay on it until the lines are changed. Changing them needs a new record.
- Claude Code picks up an edited agent file within the running session; no restart is needed (same documentation page). `CLAUDE.md` is different: a subagent receives it as it was when the session started, so a change made during a session reaches the reviewer only when it reads the file from disk, as `code-reviewer`'s instructions tell it to.

Updated on 2026-12-05: [0027](0027-no-briefs-one-walkthrough-at-the-end.md) removed the `brief` skill, so `CLAUDE.md` now carries the instruction.
