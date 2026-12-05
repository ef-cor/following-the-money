---
name: brief
description: Close a piece of work by writing its brief, having it independently reviewed and updating the attention list. Use when a feature, an analysis, a tooling change or any other unit of work is finished, before committing it.
---

# Brief, review, attention list

No work counts as done until it has passed these steps (decision 0013). The author reads the code using the brief as a guide (decision 0015), so the brief has to be accurate and has to say plainly what was not checked.

Briefs and the attention list live in `author/`, which is never committed (decision 0017). On a fresh copy of the repository the folder does not exist. Create `author/attention.md` first, then `author/briefs/`. The attention list starts with a `# Attention list` title and one sentence telling the author: "When you have read a brief, change its 'Read by the author' line to `yes, YYYY-MM-DD` and delete its line here, or tell the agent you have read it." Then the five headings named in step 5, each written with `## ` and with "None." under it. Brief numbers start again at 0001 on a fresh copy; say so in the brief, because earlier briefs exist on another machine.

When the author says they have read a brief, set its "Read by the author" line and remove its line from the attention list. Do not edit the rest of a brief after that. A brief describes the repository at the time of its work; later changes get their own brief.

1. **Write the brief.** Copy `template.md` from this skill's folder to `author/briefs/NNNN-short-title.md` with the next number. Fill in every section.
   - In the reading guide, list the files in the order a reader should take them. For each file say why it exists, what its parameters and constants do, and what happens if they change. The Q&A asks exactly these three kinds of question.
   - Under "What was verified", give the command and what it printed. Under "What was not verified", list everything else. If you did not run it, it is not verified.
   - The "Read by the author" line must say `not yet`.
   - If you changed anything in `author/` itself (marked a brief as read, added or removed attention items), say so in the brief.
2. **Run the machine checks** and put the results in the brief: `uv run pytest -q`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`.
3. **Get an independent review.** Start the `code-reviewer` subagent. For analysis code, also start `analysis-reviewer`. Give each the path of the brief and the list of changed files. Do not tell them what you think of the work or what you expect them to find. Do not pass a model or effort: that would override the fixed setting in their files (decision 0019).
4. **Record the review in the brief.** Copy every finding into the "Review" section. For each one write what you did: fixed (and how), or not fixed (and why). Never drop a finding. If you fixed anything, run the machine checks again and say so. Set the "Review" line at the top to `reviewed by <agent> on YYYY-MM-DD: <one-line verdict>`.
5. **Update `author/attention.md`.** Its five headings are "Decisions waiting for your answer", "Older records made out of date", "Briefs you have not read", "Needs your action" and "Not verified".
   - Add the brief under "Briefs you have not read", as a link like `[0002](briefs/0002-short-title.md)`.
   - Add findings you did not fix, or disagree with, under "Needs your action".
   - Add everything from "What was not verified" that matters under "Not verified".
   - Add any decision you proposed under "Decisions waiting for your answer".
   - Never remove an item the author has not answered.
6. Run `uv run pytest -q` once more: the tests check the attention list against the decisions and briefs, including that every link in the sections "Decisions waiting for your answer" and "Briefs you have not read" points at a file that exists. No test checks the other sections.
7. Tell the author, in a few lines: what was built, what the reviewer found, and what is on the attention list for them. Update this session's row in the AI usage log (`log-session`). Then commit the work yourself (decision 0023), unless it depends on an answer the author has not given yet; in that case leave it uncommitted and say why under "Needs your action". A `proposed` decision record does not stop a commit: as a proposal it is complete. Nothing in `author/` goes into a commit, and do not push. Stage every file of the work together; a commit with only part of it can fail its own tests.
