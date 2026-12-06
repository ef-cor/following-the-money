---
status: accepted
date: 2026-12-06
proposer: Claude Code
topic: project
---
# 0041: The briefing takes its causes from dated central bank announcements, and covers each refresh and the whole period

- Decided by: the author, on the attention page on 2026-12-06, answering open questions 9, 10 and 11.
  - Open question 9: "Yes the proposal makes sense", on Claude Code's proposal.
  - Open question 10: "both".
  - Open question 11: "No need to check that every number in briefing matches the computed data for now, out of scope."
- The author accepted the record in the chat on 2026-12-06.

## Context

The briefing writer is the product ([0008](0008-briefing-writer-is-the-central-product.md)), and it reports the model's predictions ([0032](0032-the-model-predicts-strong-asset-classes-and-flows-and-the-briefing-uses-it.md)). Three things about it were open:

- what it is given as evidence for why something happened (open question 9);
- what period each briefing covers (open question 10);
- how its output is tested (open question 11).

## Decision

- **Evidence for causes** comes from a dated collection of central bank announcements and policy decisions. The system searches it for the period a briefing covers and passes what it finds to the LLM. The briefing may only state causes that this evidence supports. This is a retrieval pipeline of the kind covered in the lecture.
- **Scope:** each briefing covers both the latest refresh (the latest month, since the data and the model are monthly) and the whole period since 2008.
- **Testing:** checking every number in a briefing against the computed data is out of scope for now. Every stated cause is not checked against the evidence either: where the evidence leaves a gap, the briefing says so plainly ([minor-decisions.md](minor-decisions.md), 2026-12-06).

## Alternatives and why they were dropped

- **Let the LLM explain from its own knowledge.** An LLM asked for a cause gives a plausible one whether or not it is true ([0008](0008-briefing-writer-is-the-central-product.md), and the project brief's known limits). Claude Code's reason.
- **News articles from a search service.** They are noisier and less authoritative than the central banks' own statements, and they bring terms of use and possibly costs. Claude Code's reason.
- **Only the latest refresh, or only the whole period.** The author chose both. A briefing on the latest month alone lacks the context of the period, and one on the whole period alone says nothing new each time.
- **An automated check of every number now.** Left out of scope by the author for now.

## Consequences

- The announcements are an external data set. Each source is registered with the `add-source` skill, with its terms, before the pipeline uses it.
- The briefing's figures are not checked automatically for now, so a wrong number in a briefing would not be caught by a test. Its prompt must still hand it the computed numbers rather than let it recall them.
- The retrieval pipeline, listed in the project brief under "if built", is now decided. It is built with the briefing writer if time allows.

Updated on 2026-12-06: the author settled the rest of open question 11. Causes are not checked one by one; the briefing states where the evidence leaves a gap (one line in [minor-decisions.md](minor-decisions.md)). Later the same day, the evidence was settled as the Fed's and the ECB's policy-rate decisions read from FRED, with the balance sheets as figures; the Bank of Japan's rate decisions and the wording of statements are not in it ([0043](0043-the-briefing-is-written-by-claude-through-claude-code-with-policy-decisions-from-fred-as-evidence.md)).
