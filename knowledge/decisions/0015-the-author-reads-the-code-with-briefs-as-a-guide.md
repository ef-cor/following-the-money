---
status: superseded by 0027
date: 2026-12-05
proposer: author
topic: process
---
# 0015: The author reads the code, with the briefs as a guide

- Decided by: author

## Context

Decision [0012](0012-briefs-and-independent-verification-not-line-by-line-reading.md) said the author does not aim to read or explain every line and relies on briefs and a second agent instead. Claude Code pointed out that the assessment says the Q&A may address any part of the code and that code the author cannot explain counts as not theirs. The author softened the position.

## Decision

The author reads the code and wants to understand what is happening in it, well enough to answer questions in the Q&A. The verification pipeline of decision [0013](0013-verification-pipeline.md) stays. Its job is to support the reading, not to replace it: the brief tells the author what to read, in what order and what to notice, and the second agent and the machine checks catch what a reader misses.

## Alternatives and why they were dropped

- **Decision [0012](0012-briefs-and-independent-verification-not-line-by-line-reading.md) as written (briefs and review in place of reading).** Dropped by the author, so that they can answer the Q&A.
- **A formal step that holds work back until the author has explained it (decision [0005](0005-explain-back-before-code-is-kept.md)).** Still rejected; the author did not revive it. That no step in the process waits for the reading is Claude Code's interpretation of the author's wish, not something the author said in those words.

## Consequences

- Every brief contains a reading guide: the files in reading order and, for each, why it exists, what its parameters do and what happens if they change. These are the three kinds of question the assessment names.
- The attention list shows which briefs the author has not read yet. This tracking is Claude Code's addition. It does not block anything.
- The assessment says "every line"; the author's aim is to understand what is happening. To keep the gap between the two small, the code stays small and plain.
- The exposé no longer has to announce a departure from the assessment's rule (open question 8).
