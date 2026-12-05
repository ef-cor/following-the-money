---
status: superseded by 0023
date: 2026-12-05
proposer: Claude Code
topic: process
---
# 0014: A Stop hook reminds the agent to propose commits

- Decided by: proposed by Claude Code; the author asked for the hook on 2026-12-05, the details below are Claude Code's. Accepted by the author on 2026-12-05.

## Context

Work piles up uncommitted: hours after the first commit, every file written since is still outside git. The git history is part of the evidence for the course. It shows what changed when, including when a method changed relative to when a result was seen ("honest results" in `CLAUDE.md`). A history with long gaps loses that. Remembering to commit is exactly the kind of rule an agent or a person forgets in a long session (decision [0011](0011-initial-agent-tooling.md)).

## Decision

A Stop hook (`.claude/hooks/remind_commit.py`, registered in `.claude/settings.json`) runs each time the agent finishes its turn. If there are uncommitted changes and the last commit is more than 60 minutes old, it keeps the agent from ending its turn and tells it to propose commits to the author: which files belong together and a message for each. The agent does not commit by itself; the author decides. The reminder is given at most once every 30 minutes, tracked in a file inside `.git` so it is never committed.

The two limits (60 and 30 minutes) are Claude Code's guesses, not measured. Change them if the reminder comes too often or too rarely.

## Alternatives and why they were dropped

- **Commit automatically on every save or change (GitDoc, gitwatch).** Dropped by Claude Code: it produces many commits with no meaning ("auto-save 14:32") that are hard to explain in the Q&A, and it takes the decision of what belongs together away from the author.
- **Jujutsu (`jj`), which records every change as a commit automatically.** Dropped by Claude Code: a new version control tool to learn and explain, for a problem a short hook solves.
- **Let the hook commit by itself.** Dropped by Claude Code: committing is an action the author should approve, and grouping and describing changes is part of being able to explain them.
- **Remind whenever there are uncommitted changes, without a time limit.** Dropped by Claude Code: almost every turn leaves changes, so the reminder would come after every turn and be ignored.
- **A rule in `CLAUDE.md` only.** Dropped because an instruction can be forgotten in a long session, while a hook always runs (the same reason as in decision [0011](0011-initial-agent-tooling.md)).

## Consequences

- Once an hour of work is uncommitted, the end of a turn includes a commit proposal, at most every 30 minutes. If the author declines, the reminder returns after 30 minutes.
- The hook only measures time since the last commit, not how much changed. One small edit after an hour triggers it just as a large one would.
- Claude Code reads hooks when a session starts, so the hook takes effect in the next session (or after reviewing it under `/hooks`).
- It reminds only during agent sessions. Work done outside Claude Code is not covered.
