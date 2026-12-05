---
status: accepted
date: 2026-12-05
proposer: author
topic: process
---
# 0031: The knowledge repo is read in Obsidian, with front matter, links and a live index of the decisions

- Decided by: author, who chose Obsidian as the reader, asked for the records to be browsable with working links between them and for a live index, and chose front matter over MADR's section headings. How it is done is Claude Code's: the four properties and their values, where the index file lives, and the link check.

## Context

The decision records were plain Markdown files. They named each other in the text ("decision 0017") 42 times without a single link, and their index was a table in the README kept by hand. With 29 records on the first day, the author found them hard to follow and asked whether a tool would store or show them better.

## Decision

- **Obsidian is the reader.** The author opens the whole repository as an Obsidian vault, so that `knowledge/`, `author/` and the links between them all work. Obsidian keeps its own settings in `.obsidian/`, which is personal and not committed, like `author/` ([0017](0017-files-only-the-author-reads-are-not-committed.md)).
- **Front matter.** Every record starts with four properties: `status`, `date`, `proposer` (`author` or `Claude Code`) and `topic` (`project`, `analysis`, `tools`, `process` or `repository`). They replace the Date and Status lines. The "Decided by" line stays in the text, because it holds detail that does not fit a property.
- **Links.** A record that names another links to it with an ordinary relative Markdown link, such as `[0017](0017-files-only-the-author-reads-are-not-committed.md)`. Obsidian is set to write the same kind of link instead of `[[wikilinks]]`, so the links also work on GitHub.
- **Live index.** `knowledge/decisions/index.base` is an Obsidian Bases file. It lists the records from their front matter in four views: all of them, those waiting for the author, by topic, and by who proposed them. It updates by itself. The table in the README stays, because GitHub readers, the agent and the tests use it.
- **A check.** A test fails when a record's front matter is missing or has an unknown value, when a link in `knowledge/` points at a file that does not exist, or when a `[[wikilink]]` appears there.

## Alternatives and why they were dropped

- **MADR's section headings as well** (Context and Problem Statement, Considered Options, Decision Outcome). Not chosen by the author. Claude Code had recommended against it: the current headings already cover what MADR's minimal template asks for, and renaming them in 29 records would give the reader nothing new.
- **The README table as the only index.** Dropped: it cannot be filtered or grouped, and the author asked for a live index.
- **A script that writes the README table from the front matter.** Dropped by Claude Code: one more script to explain, while a test already keeps the table and the records in step.
- **lychee as the link check.** Not used for now, on Claude Code's advice: a short test does the same for local links without a new program. lychee may be worth adding when `knowledge/sources.md` holds web addresses for the data series.
- **Wikilinks.** Dropped by Claude Code: GitHub does not show them as links and link checkers skip them.
- **`proposed-by` as the property name.** Dropped by Claude Code: the Bases documentation does not say whether a hyphen works in a property name inside a formula, so a single word avoids the question.

## Consequences

- The header and links of all 29 earlier records changed at once. A one-off script made the change and checked it by reversing it and comparing the result with the committed text; nothing else in the records changed. These are changes for browsing, so they carry no note ([0030](0030-records-are-corrected-when-superseded-or-out-of-date.md)).
- The attention page reads a record's status from its front matter.
- `index.base` works in Obsidian 1.9 or later; on GitHub it shows as a YAML file. Obsidian is registered in `knowledge/sources.md`.
- Nobody has opened the live index in Obsidian yet, so whether its four views show as intended is not verified.
