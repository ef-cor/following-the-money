---
status: accepted
date: 2026-12-05
proposer: author
topic: process
---
# 0036: Work moves through four roles, and the author routes every step

- Decided by: the author. The four roles and what each does are the author's, and so are these rules:
  - every decision starts with the author, who routes it;
  - nothing is built without the author's go-ahead;
  - the Architect's plan waits for the author;
  - every stage is shown on a web page;
  - the Pedagogue lives apart from the flow and keeps the author's questions out of git, in SQLite.

  Claude Code proposed how this is built: the stages and moves, the prompt formats, the efforts and the request guard. The author approved that plan on 2026-12-05.

## Context

Until now the project had one person and one inbox. The author decided, Claude Code proposed and built, and the attention page ([0029](0029-the-attention-list-is-a-local-interactive-web-page.md)) listed what needed the author. The author wanted to extend this along the levels of data modelling: a conceptual level (what and why), a logical level (what it is built with), and a check before anything is built. The course also requires the author to answer questions on any part of the code ([0027](0027-no-briefs-one-walkthrough-at-the-end.md)), and it grades reasons ("X instead of Y because Z").

## Decision

Four roles:

- **Author** (a person, the conceptual level) decides what is built: the idea and its direction. Every decision starts with the author, who routes it to one of three places:
  - the Architect, for a plan;
  - the Marquee, for critique;
  - "enough on its own", which is the go-ahead.
- **Architect** (an agent, the logical level) turns the idea into a plan: data, models, libraries, tools and services, each chosen against alternatives. It receives work only from the author and passes it on only to the Marquee.
- **Marquee** (an agent) looks for the plan's faults and gives a verdict: GO, GO WITH CONDITIONS or NO-GO. The verdict is advice. The author decides whether the plan goes ahead or needs more discussion.
- **Pedagogue** (an agent) works apart from the flow. It answers the author's questions on the project's concepts, tools and technologies, looked up in the code, the knowledge repo and the web. It builds a knowledge base of answers and concept notes.

The Builder, the main Claude Code session, does the building as before; it is not a new role. The reviewers keep checking results ([0028](0028-reviews-run-on-results-and-once-at-the-end.md)).

How it works:

- The attention pages show each idea's stage, one page per role: author, architect, marquee, build, done (or dropped). Every move is the author's:

  | Stage | Moves |
  |---|---|
  | author | Send to Architect · Send to Marquee · Go ahead · Drop |
  | architect (plan ready) | Send to Marquee · Revise (with a comment) · Drop |
  | marquee (review ready) | Go ahead · Reply to Marquee (with a comment or replies to objections) · Back to Architect · Back to me · Drop |
  | build | the Builder picks it up and moves it to done |

- Nothing is built without the author's go-ahead. The Architect's plan waits until the author sends it to the Marquee or asks for a revision.
- The Builder's own proposals go on the page as ideas at the author stage, not as proposed records. A record is written when the author gives the go-ahead, if the choice meets the bar of [0033](0033-a-full-record-only-for-decisions-that-matter.md).
- The Pedagogue has its own page, `/learn`, served by the same program. Its questions, answers and notes are kept in `author/pedagogue.db`, a SQLite file that is not committed ([0017](0017-files-only-the-author-reads-are-not-committed.md)), because they are one person's questions and answers.
- The records' front matter gains the proposer `architect`, for decisions that come from the Architect's plan.
- How the page starts the agents is decision [0037](0037-the-page-runs-the-roles-as-headless-claude-code.md).

## Alternatives and why they were dropped

- **The Marquee's go-ahead alone starts the build, and the author reviews afterwards.** This was Claude Code's recommendation, matching how 0034 and 0035 were built while still proposed. Dropped by the author: the build waits for the author too.
- **Claude Code decides which work goes through the Architect and the Marquee** (only work that matters, or all of it). Dropped by the author: the author decides for each item.
- **The Architect's plan goes straight to the Marquee.** Dropped by the author, who wants to see the plan first.
- **The Pedagogue's notes committed in `knowledge/learn/`.** This was Claude Code's recommendation, because the notes would show learnings. Dropped by the author: they are one person's questions and answers.
- **PostgreSQL or MongoDB for the Pedagogue's store.** The author asked for them to be explored. The author dropped both on Claude Code's comparison: each needs a server to install and keep running, plus a driver package, for one person's questions. SQLite is built into Python, is one file and has full-text search. MongoDB's licence is the SSPL.
- **Markdown files in `author/learn/`.** Readable in Obsidian, but they cannot be searched by query. Dropped by the author in favour of SQLite.

## Consequences

- Every role except the author is the same model, with different instructions and a fresh context. Their independence goes no further than that.
- The Builder must not start building an idea until the author has given the go-ahead on the page.
- Marking a record `accepted` on the strength of an answer on the page may still need a word from the author in the chat; Claude Code's own safety check asked for that before.
- The Pedagogue's answers are AI-written and are not handed in. The AI usage log declares the Pedagogue.

Updated on 2026-12-06: each role now has its own page, and "Ask Marquee again" became "Reply to Marquee", which answers the author's replies to each objection ([0038](0038-each-role-has-its-own-page-the-architect-offers-options-and-the-marquee-discusses.md)).
