---
status: accepted
date: 2026-12-05
proposer: author
topic: process
---
# 0029: The attention list is a local, interactive web page

- Decided by: author, who asked for a web app run from the repository, where they can make decisions by picking options or typing a response, instead of reading `author/attention.md`. The design below is Claude Code's.

## Context

Everything that needs the author was kept in `author/attention.md` (decision [0013](0013-verification-pipeline.md), then [0017](0017-files-only-the-author-reads-are-not-committed.md)). The author had to read it and answer in the chat. Decision [0025](0025-answer-lines-in-the-attention-list-now-a-web-page-later.md) proposed answer lines now and a web page after the submission; the author rejected that and asked for the page now.

## Decision

- `tools/attention_app.py` is a small web server, written with the Python standard library only. `uv run python tools/attention_app.py` starts it and opens the page at http://127.0.0.1:8765. It accepts connections from this computer only.
- **Decisions waiting for the author** are not kept in a list. The server reads every record in `knowledge/decisions/` on each request and shows those with status `proposed`. A new proposal appears by itself, and an accepted or rejected one disappears.
- **Everything else** is kept in `author/attention.json`, which replaces `author/attention.md`. The agent writes items there: things to do, things to do when there is time, older records made out of date (decision [0021](0021-out-of-date-statements-in-older-records-go-to-the-author.md)), and what was not verified. Each item has an id, a kind, a title, a text and, where useful, options to pick from.
- **Answers.** For each item the author can pick an option and write a comment. The page saves the answer in the same file. When the agent has acted on it, it marks the answer handled, may add a reply that the page shows, and marks the item done.
- **Getting answers to the agent.** A hook, `.claude/hooks/new_answers.py`, runs whenever the author sends the agent a message. It passes on every answer the agent has not handled yet.
- **The page** refreshes itself every few seconds, so the agent's changes show up without reloading. It keeps what the author is typing.

## Alternatives and why they were dropped

- **Answer lines in the Markdown file now, a web page later (decision [0025](0025-answer-lines-in-the-attention-list-now-a-web-page-later.md)).** Rejected by the author.
- **A web framework such as Flask.** Dropped by Claude Code: a local page for one person needs only what the standard library has, and a framework would be a new dependency to register and explain.
- **A page hosted outside the machine.** Dropped by Claude Code: it would put the author's notes on an outside service.

## Consequences

- `author/attention.md` is gone; `author/attention.json` and the page replace it. Each collaborator has their own file, as with the rest of `author/` (decision [0017](0017-files-only-the-author-reads-are-not-committed.md)).
- Proposed decisions no longer need to be copied onto the list, so the test that checked the copy is replaced by tests of the server itself.
- The agent edits JSON instead of Markdown. A broken file stops the page from loading; a test checks the real file when it exists.
- The author's answers reach the agent only when the author next sends it a message, or at the start of a session.

Updated on 2026-12-05: the page also carries the ideas of [0036](0036-work-moves-through-four-roles-and-the-author-routes-every-step.md), grouped by stage, and starts the Architect and the Marquee in the background ([0037](0037-the-page-runs-the-roles-as-headless-claude-code.md)), so their answers reach the page without a message to the agent. The server now refuses requests addressed to any host but 127.0.0.1 or localhost, and POST requests that are not JSON or come from another web site. On 2026-12-06 the one page became one page per role, with the attention list's items on the Builder's page and an overview on the author's ([0038](0038-each-role-has-its-own-page-the-architect-offers-options-and-the-marquee-discusses.md)).
