---
status: accepted
date: 2026-12-05
proposer: author
topic: repository
---
# 0018: History rewritten to remove the author's files

- Decided by: author

## Context

Decision [0017](0017-files-only-the-author-reads-are-not-committed.md) took the briefs and the attention list out of git from then on. They were still in the history: the second commit had added them and the third still contained them. The repository had no remote, so no one else had a copy of that history.

## Decision

The second and third commits were replaced by copies that do not contain `knowledge/attention.md` or `knowledge/briefs/`. Nothing else in them changed.

| | Before | After |
|---|---|---|
| Second commit | `859f976` "Record decisions [0010](0010-python-with-uv-ruff-and-pytest.md) to [0016](0016-mypy-in-strict-mode-as-the-type-checker.md), the first brief and the attention list" | `35367f7` "Record decisions [0010](0010-python-with-uv-ruff-and-pytest.md) to [0016](0016-mypy-in-strict-mode-as-the-type-checker.md)" |
| Third commit | `d011c18` "Add Python project, agent tooling and verification pipeline" | `5d02cc8`, same message |

The first commit, `c270940`, is unchanged. The replaced commits keep their original author dates; their commit dates are the time of the rewrite.

## Alternatives and why they were dropped

- **Leave the history as it was.** Dropped by the author.
- **Also fold the later changes into the old commits, so that the history looks as if the files had never existed and every commit passes its tests.** Dropped by Claude Code: it would make decisions [0017](0017-files-only-the-author-reads-are-not-committed.md) and 0018 appear in commits made before they were taken. The history is meant to show what happened when.

## Consequences

- The third commit, checked out by itself, fails two tests: its test file reads `knowledge/attention.md`, which that commit no longer contains. The commit after it fixes this.
- The message of the second commit was changed, because it mentioned files the commit no longer has.
- Commit ids written down before the rewrite no longer exist in the branch. The briefs were written before it and may still mention the old ids.
- The old commits remain recoverable on the author's machine for a time through git's reflog. They are not part of the branch and would not be pushed.
