---
status: proposed
date: 2026-12-05
proposer: Claude Code
topic: process
---
# 0033: A full record only for decisions that matter; smaller choices get one line

- Decided by: proposed by Claude Code, at the author's request. The author asked whether the number of records made sense before any analysis or model code existed, and how the records should be managed.

## Context

On 2026-12-05, the first day of the project, 32 records were written and no analysis or model code. By the topic each record now carries ([0031](0031-the-knowledge-repo-is-read-in-obsidian-with-a-live-index.md)): 18 are about the way of working, 5 about the project, 3 about the analysis, 4 about the repository and the submission, and 2 about tools.

`CLAUDE.md` asks for a record "when a choice is made between alternatives". Almost every choice qualifies, including settings such as the reviewers' model ([0019](0019-reviewers-run-on-claude-opus-5-5-at-extra-high-effort.md)) and events such as rewriting the history ([0018](0018-history-rewritten-to-remove-the-authors-files.md)). Records that describe the current setup, such as the tooling table in [0011](0011-initial-agent-tooling.md), also go out of date with each change and then have to be corrected ([0030](0030-records-are-corrected-when-superseded-or-out-of-date.md)).

The records are the raw material for the reasons the documentation must give ("X instead of Y because Z"), and the documentation has at most three pages of main text.

## Decision

1. **A full record only for a decision that matters.** A full record is written when there were real alternatives and at least one of these holds: the choice is hard or costly to undo; it shapes the data, the analysis, the model or the product; or someone is likely to ask why, in the Q&A, the documentation or the presentation. Settling an open question always gets a full record.
2. **Other choices get one line** in `knowledge/decisions/minor-decisions.md`: the date, what was chosen, instead of what, because, and who decided. If the author wants a full record for one of them, it becomes one and the line links to it.
3. **Records hold reasons, not the current setup.** What exists now and where (the tooling, file paths, settings) is described in `CLAUDE.md`, the READMEs and the configuration. A record says what was decided and why, and points to those files for the rest.
4. **Nothing is deleted or merged.** Rejected and superseded records stay. A proposed record may be rewritten until the author answers it.
5. **Existing records stay as they are.** None is moved to the one-line list; the bar applies to choices made after this record is accepted.

## Alternatives and why they were dropped

All reasons are Claude Code's.

- **Keep the current rule: a full record for every choice between alternatives.** The records keep growing faster than the work, and each one is upkeep under 0030.
- **Move existing small records, such as 0018, 0019 and 0020, to the one-line list.** It would remove records the documentation may cite, for little gain.
- **No list for small choices; their reasons go into commit messages only.** Commit messages are hard to find again and are not part of what the author reads in Obsidian.
- **Delete or merge superseded and rejected records.** They answer the assessment's question of which solutions were tried and why each was dropped.
- **A tool for decision records, such as adr-tools or log4brains.** They help with numbering and browsing, which Obsidian and the live index now cover (0031).

## Consequences

- Fewer full records. Small choices still have their reason on file, where the author can read it in Obsidian.
- Whether a choice meets the bar is a judgement, and the agent will sometimes judge wrong. The author can ask for a full record for any line.
- The live index does not show the one-line choices, because the list has no front matter.
- If accepted: `CLAUDE.md`, the decisions README and the `decision` skill change, and `knowledge/decisions/minor-decisions.md` is created.
