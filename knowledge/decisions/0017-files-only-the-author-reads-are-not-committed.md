# 0017: Files written for the author to read are not committed

- Date: 2026-12-05
- Status: accepted
- Decided by: author

## Context

The second and third commits included the briefs and the attention list (decision 0013). The author asked why, and Claude Code gave its reasons: they are evidence for the course documentation, their history shows when something was flagged and resolved, the tests read them, and they would be handed in with the code. The author decided against it.

## Decision

The files are divided into what the project needs to function and what the author needs to understand the project. The second kind is not part of any commit. The author named the briefs and the attention list.

Two things about how this was carried out are Claude Code's choices, not the author's:

- **A separate folder.** The two kinds of file are kept apart physically. The briefs and the attention list live in `author/` at the top of the repository, and that folder is listed in `.gitignore`.
- **The test for which kind a file is.** A file belongs in `author/` if it is written for the author to read and the project still runs, passes its tests in continuous integration and can be handed in without it. The agent writes these files and one local test reads them, but nothing breaks when they are absent. By that test everything under `knowledge/` stays committed: the agent needs the project brief, the open questions and the decision records to know what has been decided; the course requires the sources and the AI usage log; the experiment log is the record behind any reported result.

## Alternatives and why they were dropped

- **Commit everything (Claude Code's recommendation).** Dropped by the author. Their reason: committing these files would fix one way of working the repository for everyone. When the repository gets collaborators, each will have their own `author/` folder, so it does not belong with the codebase.
- **Keep the files where they were and ignore them one by one.** Dropped by Claude Code: a separate folder makes the rule visible, and one line in `.gitignore` covers anything added to it later.

## Consequences

- The briefs and the attention list have no history and no backup in git. If the folder is lost, they are gone.
- A fresh copy of the repository, and continuous integration, do not have them. The two tests that check the attention list moved to `tests/test_author_notes.py` and are skipped when `author/` does not exist. On a machine without the folder, nothing checks the attention list.
- The record of what each independent review found is in the briefs, so it is no longer part of what is handed in. Anything from it that the documentation needs has to be written into the documentation.
- The template for briefs moved into the `brief` skill's folder, because the skill has to work on a fresh copy.
- Search tools that respect `.gitignore` skip `author/`. To search it, the folder has to be named.
- When this was decided, the files were still in the second and third commits. Decision 0018 deals with that.
- Decision 0013 names the old locations under `knowledge/`. It is an accepted record and is not rewritten; this record gives the current location.

This record was corrected after the independent review of the change and before it was first committed: the test in the second bullet above originally contradicted itself, and two statements under "Consequences" were inaccurate.

The author's reason under "Alternatives" was added on 2026-12-05, after the record was first committed, in answer to the attention list's request for it. At the same time the author confirmed the folder's name, `author/`. Whether anything under `knowledge/` should move into it was not answered.
