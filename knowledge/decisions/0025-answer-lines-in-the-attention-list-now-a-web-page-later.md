---
status: rejected
date: 2026-12-05
proposer: Claude Code
topic: process
---
# 0025: The attention list gets answer lines now; a web page for it waits until after the submission

- Decided by: proposed by Claude Code, in answer to the author's idea of a web page

## Context

The author proposed turning `author/attention.md` into a web page, run from the repository, where they can pick an option or type an answer for each item and submit it directly. The submission is a few days away, and no analysis or product code exists yet.

## Decision

1. **Now, without code.** Each item in `author/attention.md` that needs an answer lists its options and ends with an empty `Answer:` line. The author writes the answer there, in the editor. At the start of each session the agent reads the answered items, acts on them, and removes them from the list.
2. **After the submission, if still wanted: a small local web page.**
   - The items move from `attention.md` into a structured file, `author/attention.json`: for each item an id, its section, its text and its options.
   - A script, `tools/attention_page.py`, written with the Python standard library only (`http.server`, `json`), serves one page on `http://localhost:8000`. The page lists the open items, with a button for each option and a text box, and writes what the author submits to `author/answers.json`.
   - The agent applies the answers as in step 1. The tests and the `brief` and `decision` skills read the JSON file instead of the Markdown.

## Alternatives and why they were dropped

All reasons are Claude Code's.

- **Build the web page now.** Dropped because of the deadline. It is a piece of work of its own: roughly 150 to 250 lines, changes to two skills and the tests, a brief and a review. The author would also have to be able to explain every line in the Q&A. That time is needed for the analysis, the briefing, the documentation and the presentation, none of which exist yet.
- **Keep the list as it is and answer in the chat.** It works, but the author asked for one place to make decisions.
- **A page hosted outside the machine**, for example a published page with a small database. It needs no local server, but it would put the author's notes on an outside service, and the agent could read the answers only through that service's connector.

## Consequences

- The attention list grows a few lines per item.
- The web page, if built later, can use the same structure: an item, its options, an answer.
- Either way the page would be part of the demonstration: it is where the person in the loop answers the agent.

## Outcome

Rejected by the author on 2026-12-05, who wants the web page now: to answer decisions and attention items interactively instead of reading the Markdown file. Decision [0029](0029-the-attention-list-is-a-local-interactive-web-page.md) records what was built.
