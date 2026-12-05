---
name: decision
description: Record a project decision as a numbered decision record. Use whenever a choice is made between alternatives, when the author accepts or rejects a proposal, or when an open question is settled.
---

# Record a decision

The course grades reasons ("X instead of Y because Z"), so each record must name the alternatives and say why each one lost.

1. Read `knowledge/decisions/README.md` for the template, the status values and the index.
2. Take the next free number. Name the file `NNNN-short-title-in-lowercase.md`. The title states the decision, not the topic.
3. Fill in every section of the template.
   - **Status and "Decided by":** `accepted` only if the author said so in this conversation. Your own suggestion is `proposed`. If the author turned a proposal down, set that record to `rejected` and add an "Outcome" section with their reason; if they gave none, write that none was recorded.
   - **Alternatives:** at least one real alternative with the reason it was dropped. Attribute reasons correctly: say which came from the author and which are yours.
4. Add a row to the index table in the README.
5. Keep `author/attention.md` in step: a `proposed` record gets a line under "Decisions waiting for your answer", written as a link like `[0016](../knowledge/decisions/0016-title.md)`. When the author accepts or rejects it, remove that line. The file is not committed (decision 0017); if it does not exist, the `brief` skill says how to create it.
6. If the decision settles an item in `knowledge/open-questions.md`, delete that item. Do not renumber the others.
7. If the decision changes what `knowledge/project-brief.md`, `README.md` or `CLAUDE.md` say, update them.
8. An accepted record is never rewritten. To change a decision, write a new record and set the old one's status to `superseded by NNNN`. If the new record makes a statement in an older record untrue without replacing it, leave the older record alone (decision 0021). Add an entry under "Older records made out of date" in `author/attention.md` giving the older record, the statement as it stands, what is true now and which record changed it. The author decides what happens to it.
9. Run `uv run pytest -q`. The tests check that the index and the records agree and, where `author/` exists, that the attention list agrees with them. A status must be exactly `proposed`, `accepted`, `rejected` or `superseded by NNNN`.
