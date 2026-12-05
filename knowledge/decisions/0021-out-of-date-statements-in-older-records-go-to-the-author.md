---
status: superseded by 0030
date: 2026-12-05
proposer: author
topic: process
---
# 0021: When a newer decision makes an older record out of date, the author decides what happens to it

- Decided by: author. The form of the entry on the attention list is Claude Code's.

## Context

A record is never rewritten after it is accepted (`knowledge/decisions/README.md`). Later decisions have made statements in several accepted records untrue. For example, decision [0013](0013-verification-pipeline.md) names `knowledge/attention.md`, which decision [0017](0017-files-only-the-author-reads-are-not-committed.md) moved to `author/attention.md`. The attention list asked the author whether small factual corrections to accepted records should be allowed.

## Decision

When a newer decision makes a statement in an older record untrue, the agent does not change the older record. It adds an entry to the author's attention list, under "Older records made out of date", that gives:

- the older record and the statement as it stands;
- what is true now, and which record changed it.

The author then decides how to proceed with each entry, for example: leave the older record as history, correct it, or replace it with a new record.

## Alternatives and why they were dropped

- **Leave older records as they are, as history.** Claude Code's earlier recommendation. Dropped by the author in favour of deciding each case; no further reason was recorded.
- **Let the agent make small factual corrections itself.** Not chosen by the author, who keeps the decision.

## Consequences

- When the agent writes a new record, it has to check which older records the new one contradicts. The `decision` skill says so.
- The entries live in `author/attention.md`, which is not committed (decision [0017](0017-files-only-the-author-reads-are-not-committed.md)). Someone with a fresh copy of the repository sees the older records as they are, without the entries.
- A statement that is wrong for another reason, not because of a newer decision, is not covered by the rule as the author stated it. Decision [0014](0014-stop-hook-reminds-agent-to-propose-commits.md)'s "hours after the first commit" is such a case. It is listed in the same section for now.
- The rule does not say whether a record may be corrected before it is first committed, as decision [0017](0017-files-only-the-author-reads-are-not-committed.md) was. That question stays on the attention list.
