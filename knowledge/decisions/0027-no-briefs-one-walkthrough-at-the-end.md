---
status: accepted
date: 2026-12-05
proposer: author
topic: process
---
# 0027: No briefs per piece of work; one walkthrough of the project at the end

- Decided by: author

## Context

Decision [0013](0013-verification-pipeline.md) required a brief and an independent review for every piece of work. Decision [0015](0015-the-author-reads-the-code-with-briefs-as-a-guide.md) made the briefs the author's guide to the code, and asked for small, plain code so that the author could explain every line. Four briefs were written. The author found them too expensive and in the way of development: "It doesn't make sense to keep generating these expensive briefs. Better to have a project walkthrough at the end." The author also said not to keep fretting over the length of the code; that concern had come with the briefs.

## Decision

- No brief is written per piece of work. The `brief` skill is removed.
- At the end of the project, one walkthrough of the whole codebase is written for the author, to prepare for the Q&A. For each file it says why it exists, what its parameters do and what happens if they change.
- The length of the code is not a goal. Code should still be clear enough to explain.
- What stays from decision [0013](0013-verification-pipeline.md): the machine checks (the edit hook, the tests, continuous integration) and the attention list. What stays from decision [0015](0015-the-author-reads-the-code-with-briefs-as-a-guide.md): the author reads the code and must be able to answer questions on it; the walkthrough is now the guide.
- Whether independent reviews continue, and when, is proposed separately in decision 0028.

## Alternatives and why they were dropped

- **Keep a brief for every piece of work (decisions [0013](0013-verification-pipeline.md) and [0015](0015-the-author-reads-the-code-with-briefs-as-a-guide.md)).** Dropped by the author: too expensive, and it slows development.

## Consequences

- Decisions [0013](0013-verification-pipeline.md) and [0015](0015-the-author-reads-the-code-with-briefs-as-a-guide.md) are superseded.
- Between now and the end, commit messages and the attention list are the record of each piece of work.
- Claude Code notes that the author has no guide to the code until the walkthrough exists. The walkthrough has to be written early enough for the author to read it before the presentation.
- The four existing briefs stayed in `author/briefs/` as local notes until the author deleted them. The test that tracked unread briefs is removed.

Updated on 2026-12-05: the author deleted the four old briefs.
