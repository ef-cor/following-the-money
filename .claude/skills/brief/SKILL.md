---
name: brief
description: Close a piece of work by writing its brief, having it independently reviewed and updating the attention list. Use when a feature, an analysis, a tooling change or any other unit of work is finished, before proposing a commit.
---

# Brief, review, attention list

No work counts as done until it has passed these steps (decision 0013). The author reads the code using the brief as a guide (decision 0015), so the brief has to be accurate and has to say plainly what was not checked.

1. **Write the brief.** Copy the template from `knowledge/briefs/README.md` into a new file there with the next number. Fill in every section.
   - In the reading guide, list the files in the order a reader should take them. For each file say why it exists, what its parameters and constants do, and what happens if they change. The Q&A asks exactly these three kinds of question.
   - Under "What was verified", give the command and what it printed. Under "What was not verified", list everything else. If you did not run it, it is not verified.
2. **Run the machine checks** and put the results in the brief: `uv run pytest -q`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`.
3. **Get an independent review.** Start the `code-reviewer` subagent. For analysis code, also start `analysis-reviewer`. Give each the path of the brief and the list of changed files. Do not tell them what you think of the work or what you expect them to find.
4. **Record the review in the brief.** Copy every finding into the "Review" section. For each one write what you did: fixed (and how), or not fixed (and why). Never drop a finding. If you fixed anything, run the machine checks again and say so. Set the "Review" line at the top.
5. **Update `knowledge/attention.md`.**
   - Add the brief under "Briefs you have not read".
   - Add findings you did not fix, or disagree with, under "Needs your action".
   - Add everything from "What was not verified" that matters under "Not verified".
   - Add any decision you proposed under "Decisions waiting for your answer".
   - Never remove an item the author has not answered.
6. Run `uv run pytest -q` once more: the tests check the attention list against the decisions and briefs.
7. Tell the author, in a few lines: what was built, what the reviewer found, and what is on the attention list for them. Then propose the commit.
