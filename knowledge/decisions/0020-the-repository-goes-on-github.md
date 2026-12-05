---
status: accepted
date: 2026-12-05
proposer: author
topic: repository
---
# 0020: The repository goes on GitHub

- Decided by: author

## Context

The repository had no remote. The continuous integration workflow (`.github/workflows/ci.yml`) had never run, because it runs only on GitHub. The course requires a half-page exposé before the work starts, and the code has to be handed in with the documentation.

## Decision

The repository is pushed to GitHub. The author sends the exposé to the lecturer by email, together with the link to the repository. The exposé is the project brief, `knowledge/project-brief.md`, which the author has approved.

## Alternatives and why they were dropped

- **No remote; hand the code in as files.** Dropped by the author, who wants to send the link with the exposé. Claude Code adds two consequences of keeping it local: continuous integration would never run, and the code would have no copy off this machine.
- **Another host, such as GitLab.** Not considered by the author. Claude Code notes that the workflow is written for GitHub Actions and would have to be rewritten for another host.

## Consequences

- Continuous integration runs for the first time on the first push. Until it has passed there, it stays under "Not verified" on the attention list.
- `author/` is not pushed (decision [0017](0017-files-only-the-author-reads-are-not-committed.md)), so the attention list still has no copy off this machine.
- Whether the repository is public or private is not decided. The lecturer has to be able to open the link.
- The history was rewritten before the first push (decision [0018](0018-history-rewritten-to-remove-the-authors-files.md)), so the replaced commits are not pushed.

Updated on 2026-12-05: there are no briefs any more ([0027](0027-no-briefs-one-walkthrough-at-the-end.md)).
