---
status: accepted
date: 2026-12-06
proposer: author
topic: process
---
# 0038: Each role has its own page; the Architect offers options to pick, and the Marquee discusses its objections

- Decided by: the author asked for the three things on 2026-12-06: a dedicated page per role that shows its progress and lets the author comment on open points, a plan that comes with options the author picks between, and a Marquee review the author can reason with. How they are built is Claude Code's proposal, accepted by the author on 2026-12-06.

## Context

Decision [0036](0036-work-moves-through-four-roles-and-the-author-routes-every-step.md) put every idea's stages on one attention page ([0029](0029-the-attention-list-is-a-local-interactive-web-page.md)). In use, the author found it bare: everything sat on one long page; a plan's choices were prose under "What the author must decide", answerable only in one comment; and the only answer to a review was to ask for it again. While a role worked, the page showed only "working · n min".

## Decision

- **A page per role**, all served by the same program and drawn by one page file that reads its path: `/` for the author (what waits for the author on every page, the ideas at the author's stage, and a tracker of where every idea stands), `/architect`, `/marquee`, `/builder` (ideas with the go-ahead and the Builder's own items) and `/learn` for the Pedagogue. A tab bar on every page shows how many items need the author there and which roles are working.
- **Progress while a role works.** The role run streams Claude Code's output (`stream-json`), and each file it reads or search it makes appears on its page as a short line ([`tools/roles.py`](../../tools/roles.py)).
- **The Architect's decision points.** A plan ends with its choices for the author as structured points: a question, two to four options and one recommended. The page shows each point as option cards; the author picks one or describes another approach, and can comment on each. Picks are saved as they are made and travel with the author's next move. A point the author leaves alone keeps the recommendation, marked as left standing.
- **The Marquee's objections.** A review ends with its objections as structured points, each with a severity (condition, concern, note) and a status (open, met, withdrawn). The author can agree or disagree with each one and say why. The move "Reply to Marquee" replaces "Ask Marquee again": the Marquee answers each reply, keeps or withdraws the objection, and gives its verdict again. The page shows the conversation under each objection.
- The points are JSON in a fenced block at the end of the role's answer. The agent files give the format; if a block cannot be read, the whole answer is shown as text and the author answers in the comment.

## Alternatives and why they were dropped

All reasons are Claude Code's.

- **Keep one page, with tabs inside it.** Less code, but each role's work would still be mixed with the others', which is what the author found hard to follow.
- **A separate HTML file per role.** Simpler to read one file, but the idea card, the history and the forms would be written four times.
- **Claude Code's `--json-schema` structured output** instead of a JSON block. It guarantees valid JSON, but the whole answer becomes JSON, the plan's prose moves into a field, and the format is fixed in the command line rather than readable in the agent file. The block degrades to plain text when it fails.
- **Reading the options from the prose plan** (headings and bullets). No format change for the roles, but fragile: one heading written differently and the options are lost silently.
- **A free chat with the Marquee** instead of replies per objection. Closer to a conversation, but the author's point and the Marquee's answer would not stay attached to the objection they are about, and each message would be a run of several minutes.
- **A faster effort for the Marquee's replies.** Replies take as long as a review (minutes, at extra-high effort). Left as it is so that both kinds of run match [0037](0037-the-page-runs-the-roles-as-headless-claude-code.md); it is one line in the agent file if the wait is too long.

## Consequences

- The author can steer a plan without rewriting it in a comment, and can argue with a review instead of only accepting or re-running it.
- The roles must write valid JSON at the end of their answers. A test covers a broken block; a role that writes one is shown as text with a warning.
- The server writes the attention file at every step of a running role, so writes are more frequent. They stay under the server's lock; the Builder's own edits of the file are not under that lock.
- Older plans written before this record have no points; "Revise" gives a plan in the new form.
