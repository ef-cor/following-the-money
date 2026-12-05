---
status: accepted
date: 2026-12-05
proposer: author
topic: process
---
# 0023: The agent commits its own finished work

- Decided by: author, who said the agent does not need to propose commits when it is confident they should be made, and that everything the author needs to look at belongs in the attention list. Claude Code's reading, not yet confirmed by the author: what counts as confident, and that pushing and rewriting history stay with the author.

## Context

Decision [0014](0014-stop-hook-reminds-agent-to-propose-commits.md) set up a Stop hook that, once work had been uncommitted for an hour, told the agent to propose commits; the agent did not commit by itself. The author wanted work committed automatically and saw that it was not happening. The hook only ever asked for a proposal, and every commit waited for the author's word.

## Decision

The agent commits its own work without asking when it is confident the work should be committed. Confident means all of these hold:

- the work is finished, the machine checks pass, any review that applies to it is done, and the attention list is up to date;
- the work does not depend on an answer the author has not given yet. A decision record with status `proposed` can be committed: as a proposal it is complete;
- this session's row in the AI usage log is up to date.

The files of one piece of work go into one commit, with a message that says what changed and why. When the agent is not confident, it leaves the work uncommitted and says why on the attention list, under "Needs your action".

The agent never commits `author/` (decision [0017](0017-files-only-the-author-reads-are-not-committed.md)). It does not push, amend, rebase or otherwise rewrite history unless the author asks for that particular step, as they did for decision 0018.

The Stop hook stays, with the same limits: it speaks when there are uncommitted changes and the last commit is more than 60 minutes old, and at most every 30 minutes. Its message now tells the agent to commit each piece of work that is finished and verified, to leave everything else uncommitted (including work that waits for the author's answer) and say on the attention list what it is and why, and not to start new work because of the reminder.

## Alternatives and why they were dropped

- **Keep decision [0014](0014-stop-hook-reminds-agent-to-propose-commits.md): the agent proposes, the author approves.** Dropped by the author.
- **Let the hook commit by itself, for example everything on every stop.** Dropped by Claude Code: the commits would have no meaningful messages, would mix unfinished and unreviewed work into the history, and would take the grouping of changes away from anyone who can explain it. Decision [0014](0014-stop-hook-reminds-agent-to-propose-commits.md) gave the last of these reasons too; its other reason, that the author should approve each commit, is the one this record drops.
- **Let the agent push as well.** Dropped by Claude Code: a push publishes the work, and whether the repository is public is not decided (decision [0020](0020-the-repository-goes-on-github.md)).

## Consequences

- Commits appear without the author seeing them first. The commit messages, and the attention list, are how the author follows them.
- Where a review applies, work is committed only after it. Fixes the agent makes after a review are checked by the machine checks only: they are not reviewed again, and no person sees them before they enter the history.
- In a session that asks before running commands, `git add` and `git commit` still need the author's permission each time. The allow list in `.claude/settings.json` does not cover them; whether it should is the author's choice.
- The hook measures time since the last commit, not since the changes. While the agent keeps committing finished pieces, leftover uncommitted work is not flagged by the hook; the agent has to put it on the attention list itself.
- Decision [0014](0014-stop-hook-reminds-agent-to-propose-commits.md) is superseded by this record.
