---
status: proposed
date: 2026-12-06
proposer: Claude Code
topic: process
---
# 0033: How decisions are recorded: a full record only for decisions that matter, one line for the rest, corrected in place

- Decided by: keeping reasons in the repository from the first day was the author's decision of 2026-12-05 (was 0003), and so was the rule for correcting records (was 0030). The bar for a full record and the one-line list are Claude Code's proposal of 2026-12-05, made at the author's request. Applying the bar to the existing records, and merging or folding them, is the author's change of 2026-12-06.

## Context

The documentation must give a reason for every non-obvious choice, describe what went wrong, and declare all AI use; undeclared AI use counts as a violation of the declaration of authorship. It has at most three pages of main text.

On 2026-12-05, the first day, 32 records were written and no analysis or model code; 18 of them were about the way of working. `CLAUDE.md` asked for a record for every choice between alternatives, so settings and events got records too, and records that described the current setup went out of date with each change. On 2026-12-06 the author found that most of the early records had lost their relevance as the project changed, yet carried the same weight as the new ones, and asked for fewer.

## Decision

1. **Reasons are written down when the choice is made** (was 0003). Every working session with an AI tool gets a row in [the AI usage log](../ai-usage.md).
2. **A full record only for a decision that matters.** There were real alternatives, and at least one of these holds: the choice is hard or costly to undo; it shapes the data, the analysis, the model or the product; or someone is likely to ask why, in the Q&A, the documentation or the presentation. Settling an open question always gets a full record.
3. **Other choices get one line** in [minor-decisions.md](minor-decisions.md): the date, what was chosen, instead of what, because, and who decided. If the author wants a full record for one of them, it becomes one and the line links to it.
4. **Records hold reasons, not the current setup.** What exists now and where (the tooling, file paths, settings) is described in `CLAUDE.md`, the READMEs and the configuration.
5. **A record is corrected when it is superseded or its facts change** (was 0030). The author's words: "A decision record can be changed, when done automatically with a need for example when it is superseded or the facts in it has changed over time. It can be updated with a note. But other times when I need it to be changed for example to make it browse-able in obsidian and fixing the links between them. This is a meta update which doesnt require a note and is allowed. I am also not in favor of creating more and more notes." So the agent corrects the older record itself and adds one line at the end, starting "Updated on YYYY-MM-DD:"; a later correction adds to that line. A status change and changes for browsing need no note. What a record decided and the reasons it gave are not rewritten; a change of direction is a new record.
6. **The bar applies to the old records too.** On 2026-12-06, 19 of the 38 records were merged into the record that stays on their subject, or folded into one line each. A merged record's dropped alternatives and their reasons move into the record that stays, marked with the old number, so what was tried and why it was dropped stays on file. Numbers are never reused. The "Removed numbers" table in the [README](README.md) says where each one went, and git keeps the old files.

## Alternatives and why they were dropped

- **Reconstruct the reasons when writing the documentation** (was 0003). Dropped by the author: reasons and failed attempts are forgotten within weeks, and a reconstructed account is less honest than one written at the time.
- **Rely on git commit messages** (was 0003). Dropped by the author: commits record what changed, not which alternatives were considered and rejected. Claude Code adds that they are hard to find again and are not what the author reads in Obsidian.
- **A full record for every choice between alternatives**, the rule until then. Claude Code: the records grew faster than the work, and each one was upkeep.
- **Keep the existing records as they are, and apply the bar only to new choices.** Claude Code's first proposal. Dropped by the author on 2026-12-06: the old records would keep the same weight as the new ones.
- **Delete superseded and rejected records outright.** Claude Code: they answer the assessment's question of which solutions were tried and why each was dropped, so their reasons are merged, not lost.
- **Send every out-of-date statement to the author to decide** (was 0021, then an alternative in 0030). Dropped by the author, who wants such corrections made automatically.
- **Never change a record after it is written; always write a new one** (was 0030). Offered on the attention page; not chosen by the author.
- **Keep the original text and add a dated note for each change under a "Later" heading** (was 0030). Claude Code's draft. Dropped: the author does not want more and more notes.
- **A tool for decision records, such as adr-tools or log4brains.** Claude Code: they help with numbering and browsing, which Obsidian and the live index already cover.

## Consequences

- 19 full records stay. The documentation draws its reasons from them and from the one-line list.
- Whether a choice meets the bar is a judgement, and the agent will sometimes judge wrong. The author can ask for a full record for any line.
- The live index does not show the one-line choices, because the list has no front matter.
- An old number in a commit message or in the AI usage log is found through the "Removed numbers" table.
- Rules 1 and 5 were accepted by the author as records 0003 and 0030. Until this record is answered they stand in a proposed record; answering it decides the bar and the clean-up, not those two rules.
