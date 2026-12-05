---
status: accepted
date: 2026-12-05
proposer: author
topic: process
---
# 0030: A record is corrected when it is superseded or its facts change; changes for browsing need no note

- Decided by: author, in answer to the attention page's question whether a record may be changed after it is written, and confirmed in the chat. Keeping each record to one "Updated" line is Claude Code's reading of the author's wish for few notes.

## Context

The decisions README said that a record is never rewritten after it is accepted. Decision [0021](0021-out-of-date-statements-in-older-records-go-to-the-author.md) sent every statement that a newer decision made untrue to the author's attention list, to be decided one at a time. By 2026-12-05 the attention page held such items for five records, and two records had already been changed after they were written, 0017 and 0023, each with a note. The author is also making the records browsable in Obsidian ([0031](0031-the-knowledge-repo-is-read-in-obsidian-with-a-live-index.md)), which changes the header and the links of every record.

## Decision

The author's words: "A decision record can be changed, when done automatically with a need for example when it is superseded or the facts in it has changed over time. It can be updated with a note. But other times when I need it to be changed for example to make it browse-able in obsidian and fixing the links between them. This is a meta update which doesnt require a note and is allowed. I am also not in favor of creating more and more notes."

- **Superseded, or facts changed.** The agent changes the older record itself, without asking. It sets the status to `superseded by NNNN`, or it corrects the statement that is no longer true. A correction gets one line at the end of the record, starting "Updated on YYYY-MM-DD:", that says what changed and which record changed it. A status change needs no line, because the status says it.
- **Changes for browsing.** Front matter, links between records and other changes that leave the wording as it was need no note.
- **Few notes.** A record has one "Updated" line. A later correction adds to that line instead of starting a new one. (Claude Code's reading.)
- What a record decided, and the reasons given at the time, are not rewritten. A change of direction is still a new record that supersedes the old one.

## Alternatives and why they were dropped

- **Decision 0021: every out-of-date statement goes to the author, who decides each one.** Dropped by the author, who wants such corrections made automatically.
- **No change after a record is written; always write a new record.** One of the two options on the attention page. Not chosen by the author.
- **Leave the original text and append a dated note for each change under a "Later" heading.** Claude Code's draft proposal. Dropped: the author does not want more and more notes, and wants the text itself corrected.

## Consequences

- Decision 0021 is superseded. The agent no longer adds `older-record` items to the attention page.
- When the agent writes a record, it checks which older records the new one makes untrue and corrects them in the same piece of work. The `decision` skill says so.
- Git keeps every earlier version of a record. What a record said before a correction can be read in its history, not in the record itself.
- The first corrections under this rule were made the same day, to 0011, 0017, 0019, 0020 and 0027.
