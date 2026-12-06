---
name: decision
description: Record a project decision as a numbered decision record. Use whenever a choice is made between alternatives, when the author accepts or rejects a proposal, or when an open question is settled.
---

# Record a decision

The course grades reasons ("X instead of Y because Z"), so each record must name the alternatives and say why each one lost.

1. Read `knowledge/decisions/README.md` for the template, the front matter values, the rule for changing records and the index. Check the bar of decision 0033 first: a full record only when there were real alternatives and the choice is hard or costly to undo, shapes the data, the analysis, the model or the product, or is likely to be asked about; settling an open question always gets one. Otherwise add one line to `knowledge/decisions/minor-decisions.md` in the format its header gives, and stop here.
2. Take the next free number. Name the file `NNNN-short-title-in-lowercase.md`. The title states the decision, not the topic.
3. Copy the template and fill in every part.
   - **Front matter:** `status`, `date`, `proposer` and `topic`, with exactly the values the README lists. The live index reads them, and a test rejects any other value.
   - **Status and "Decided by":** `accepted` only if the author said so in this conversation. Your own suggestion is `proposed`. A suggestion of something new to build goes on the attention page as an idea first, not as a record (decision 0036); the record follows the author's go-ahead. For an idea with the go-ahead, take the record's parts from the idea's thread as `CLAUDE.md` describes, with proposer `architect` when the plan came from the Architect. If the author turned a proposal down, set that record to `rejected` and add an "Outcome" section with their reason; if they gave none, write that none was recorded. The "Decided by" line says who decided and which parts are whose.
   - **Alternatives:** at least one real alternative with the reason it was dropped. Attribute reasons correctly: say which came from the author and which are yours.
   - **Links:** every other record named in the text is a relative Markdown link, like `[0017](0017-files-only-the-author-reads-are-not-committed.md)`. Other files in the repository are linked the same way, with a relative path. Never write a `[[wikilink]]`: GitHub does not show it as a link.
4. Add a row to the index table in the README. The live index, `index.base`, needs nothing: it reads the front matter.
5. A `proposed` record appears on the author's attention page by itself (decision 0029), so nothing has to be added to a list. When the author answers it there, the answer arrives through the answers hook: act on it, then mark the answer handled as `CLAUDE.md` describes.
6. If the decision settles an item in `knowledge/open-questions.md`, delete that item; if it settles only part of it, cut the item down to what is still open. Do not renumber the others.
7. If the decision changes what `knowledge/project-brief.md`, `README.md` or `CLAUDE.md` say, update them.
8. Bring older records in line, in the same piece of work (decision 0033). Do not ask the author and do not add items to the attention page for this.
   - If the new record replaces an older one, set the older one's `status` to `superseded by NNNN` in its front matter and in the index. No note is needed.
   - If the new record makes a statement in an older record untrue without replacing it, correct that statement. Then add one line at the end of the older record: `Updated on YYYY-MM-DD: what changed, and a link to the record that changed it.` If the record already has an "Updated" line, add to it instead of writing a second one.
   - Never rewrite what an older record decided or the reasons it gave at the time.
   - To find the older records affected, search the decisions folder for the subjects the new record changes, such as file names, tools and numbers.
9. Run `uv run pytest -q`. The tests check that the index and the records agree, that every record's front matter is complete and valid, that every link in `knowledge/` points at a file that exists, and, where `author/` exists, that the attention file is well formed.
