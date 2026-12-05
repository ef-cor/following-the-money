---
status: superseded by 0027
date: 2026-12-05
proposer: Claude Code
topic: process
---
# 0013: The verification pipeline: brief, independent review, machine checks, attention list

- Decided by: proposed by Claude Code; accepted by the author on 2026-12-05. At acceptance the author also decided to read the code (decision [0015](0015-the-author-reads-the-code-with-briefs-as-a-guide.md)), so the last paragraph of the decision was changed to say so, and stage 3 was reworded to say where each check runs.

## Context

Decision [0012](0012-briefs-and-independent-verification-not-line-by-line-reading.md) says the author relies on briefs and independent verification in place of reading every line, and needs to know where their attention is required. This record proposes how that works in practice.

## Decision

Every piece of work passes four stages before it counts as done.

1. **Brief.** The writing agent adds a file to `knowledge/briefs/`. It states what was built and why; for each module, why it exists, what its main parameters do and what happens if they change; what was verified and how, with the commands and their results; what was not verified; and what needs the author.
2. **Independent review.** A reviewer subagent that has not seen the writing conversation reads the code and the brief and checks that the code does what the brief says and that the tests test behaviour, not just that the code runs. Analysis work also goes to the existing `analysis-reviewer`. The verdict is written into the brief. The writing agent may not mark its own work as verified.
3. **Machine checks.** Tests, lint, strict type checking and checks on the shape of data when it is loaded. Lint and type checks run in the hook after every edit; all checks run in continuous integration. None of them depends on a model's judgement.
4. **Attention list.** One file, `knowledge/attention.md`, lists everything that needs the author: proposed decisions waiting for an answer, reviewer findings the writing agent could not fix or disagreed with, claims nobody verified, and anything costly or hard to undo. An item leaves the list only when the author answers it. A test checks that every proposed decision is on the list.

The author reads the attention list, the briefs and the code, using each brief as the guide to the code (decision [0015](0015-the-author-reads-the-code-with-briefs-as-a-guide.md)).

## Alternatives and why they were dropped

- **The author reads everything.** Rejected by decision 0012.
- **Tests only.** Dropped because the agent that wrote the code also writes the tests, so a misunderstanding of the task shows up in both and the tests pass.
- **Review only, no machine checks.** Dropped because a reviewer of the same model family can share the writer's blind spots; checks that run code do not.
- **Attention items scattered across briefs and decision records.** Dropped because the author would have to read everything to find what needs them, which is the problem being solved.

## Consequences

- A second subagent for code review, a `brief` skill, a type checker and the attention list have to be built.
- Each piece of work costs an extra review run.
- The reviewer and the writer are the same kind of model. How often the reviewer catches real problems, and what it misses, is not known in advance. Recording that as the project goes is a finding for the case study in its own right.
- This does not remove the conflict with the assessment rule described in decision 0012.
