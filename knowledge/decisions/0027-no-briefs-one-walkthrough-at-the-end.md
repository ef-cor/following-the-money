---
status: accepted
date: 2026-12-05
proposer: author
topic: process
---
# 0027: No briefs per piece of work; one walkthrough of the project at the end

- Decided by: author

## Context

Decision 0013 required a brief and an independent review for every piece of work. Decision 0015 made the briefs the author's guide to the code, and asked for small, plain code so that the author could explain every line. Four briefs were written. The author found them too expensive and in the way of development: "It doesn't make sense to keep generating these expensive briefs. Better to have a project walkthrough at the end." The author also said not to keep fretting over the length of the code; that concern had come with the briefs.

## Decision

- No brief is written per piece of work. The `brief` skill is removed.
- At the end of the project, one walkthrough of the whole codebase is written for the author, to prepare for the Q&A. For each file it says why it exists, what its parameters do and what happens if they change.
- The length of the code is not a goal. Code should still be clear enough to explain.
- What stays from decision 0013: the machine checks (the edit hook, the tests, continuous integration) and the attention list. What stays from decision 0015: the author reads the code and must be able to answer questions on it; the walkthrough is now the guide.
- Whether independent reviews continue, and when, is proposed separately in decision 0028.

## Alternatives and why they were dropped

- **Keep a brief for every piece of work (decisions 0013 and 0015).** Dropped by the author: too expensive, and it slows development.

## Tried before

How the author comes to understand code the agent writes went through four steps before this record. They were merged into it on 2026-12-06.

- **The author explains each module back before it is kept (was 0005).** Proposed by Claude Code, because the assessment says the author must understand every line handed in. Rejected by the author: all the code is written by AI and already exceeds what a person can read, and the author's attention is better spent on why each decision was taken, where attention is needed and what to know.
- **Briefs and independent verification instead of reading every line (was 0012).** The author's decision: each piece of work came with a brief saying what was done, and a second agent checked how it was done. Claude Code pointed out that this conflicts with `docs/Documentation_of_learnings.txt`: "you must understand every line you hand in. Questions in the Q&A may address any part of the code, for example why a function exists, what a parameter does, or what happens if you change it. Code you cannot explain counts as not yours." For that reason the author replaced it with 0015.
- **A pipeline of four stages for every piece of work: brief, independent review, machine checks, attention list (was 0013).** Proposed by Claude Code and accepted by the author. The machine checks and the attention list stay; why there are both checks and a reviewer is now in [0028](0028-reviews-run-on-results-and-once-at-the-end.md), and the attention list is [0029](0029-the-attention-list-is-a-local-interactive-web-page.md). The brief for each piece of work is what this record drops.
- **The author reads the code, with each brief as the reading guide (was 0015).** The author's decision, so that they can answer the Q&A. Each brief said, for each file, why it exists, what its parameters do and what happens if they change. Dropped by this record as too expensive; the walkthrough at the end takes the briefs' place.

## Consequences

- Decisions 0013 and 0015 are superseded.
- Between now and the end, commit messages and the attention list are the record of each piece of work.
- Claude Code notes that the author has no guide to the code until the walkthrough exists. The walkthrough has to be written early enough for the author to read it before the presentation.
- The four existing briefs stayed in `author/briefs/` as local notes until the author deleted them. The test that tracked unread briefs is removed.

Updated on 2026-12-05: the author deleted the four old briefs. On 2026-12-06, records 0005, 0012, 0013 and 0015 were merged into this one ([0033](0033-how-decisions-are-recorded.md)).
