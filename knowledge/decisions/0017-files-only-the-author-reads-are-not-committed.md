---
status: accepted
date: 2026-12-05
proposer: author
topic: repository
---
# 0017: Files written for the author to read are not committed

- Decided by: author

## Context

The second and third commits included the briefs and the attention list (decision 0013, now in [0027](0027-no-briefs-one-walkthrough-at-the-end.md)). The author asked why, and Claude Code gave its reasons: they are evidence for the course documentation, their history shows when something was flagged and resolved, the tests read them, and they would be handed in with the code. The author decided against it.

## Decision

The files are divided into what the project needs to function and what the author needs to understand the project. The second kind is not part of any commit. The author named the briefs and the attention list.

Two things about how this was carried out are Claude Code's choices, not the author's:

- **A separate folder.** The two kinds of file are kept apart physically. What is written for the author lives in `author/` at the top of the repository: the attention list, `author/attention.json` ([0029](0029-the-attention-list-is-a-local-interactive-web-page.md)), and at the end the walkthrough ([0027](0027-no-briefs-one-walkthrough-at-the-end.md)). The folder is listed in `.gitignore`.
- **The test for which kind a file is.** A file belongs in `author/` if it is written for the author to read and the project still runs, passes its tests in continuous integration and can be handed in without it. The agent writes these files and one local test reads them, but nothing breaks when they are absent. By that test everything under `knowledge/` stays committed: the agent needs the project brief, the open questions and the decision records to know what has been decided; the course requires the sources and the AI usage log; the experiment log is the record behind any reported result.

## Alternatives and why they were dropped

- **Commit everything (Claude Code's recommendation).** Dropped by the author. Their reason: committing these files would fix one way of working the repository for everyone. When the repository gets collaborators, each will have their own `author/` folder, so it does not belong with the codebase.
- **Keep the files where they were and ignore them one by one.** Dropped by Claude Code: a separate folder makes the rule visible, and one line in `.gitignore` covers anything added to it later.

## Consequences

- The files in `author/` have no history and no backup in git. If the folder is lost, they are gone.
- A fresh copy of the repository, and continuous integration, do not have them. The test that checks the attention file, in `tests/test_attention_app.py`, is skipped when `author/` does not exist. On a machine without the folder, nothing checks it.
- The record of what the first four independent reviews found was in the briefs, which the author deleted after [0027](0027-no-briefs-one-walkthrough-at-the-end.md), so it is not part of what is handed in.
- The template for briefs moved into the `brief` skill's folder; [0027](0027-no-briefs-one-walkthrough-at-the-end.md) removed that skill.
- Search tools that respect `.gitignore` skip `author/`. To search it, the folder has to be named.
- When this was decided, the files were still in the second and third commits. The history was then rewritten to remove them (decision 0018, now one line in [minor-decisions.md](minor-decisions.md)).
- Decision 0013 (now in [0027](0027-no-briefs-one-walkthrough-at-the-end.md)) named the old locations under `knowledge/`; this record gives the current location.

This record was corrected after the independent review of the change and before it was first committed: the test in the second bullet above originally contradicted itself, and two statements under "Consequences" were inaccurate.

The author's reason under "Alternatives" was added on 2026-12-05, after the record was first committed, in answer to the attention list's request for it. At the same time the author confirmed the folder's name, `author/`. Whether anything under `knowledge/` should move into it was not answered.

Updated on 2026-12-05: the statements about the briefs, the attention list and its test describe the files as they are after [0027](0027-no-briefs-one-walkthrough-at-the-end.md) and [0029](0029-the-attention-list-is-a-local-interactive-web-page.md). `author/` also holds the Pedagogue's questions, answers and notes, `author/pedagogue.db` ([0036](0036-work-moves-through-four-roles-and-the-author-routes-every-step.md)); they are one person's, and nothing needs them to run or test the project. On 2026-12-06, records 0013 and 0018 were merged or folded ([0033](0033-how-decisions-are-recorded.md)), and the statements about them now say where they went.
