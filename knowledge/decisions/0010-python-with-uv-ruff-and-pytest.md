---
status: accepted
date: 2026-12-05
proposer: Claude Code
topic: tools
---
# 0010: Python, with uv, ruff and pytest

- Decided by: proposed by Claude Code; accepted by the author on 2026-12-05, after asking for Rust to be considered

## Context

Decision [0009](0009-scaffold-ai-tooling-up-front.md) asks for the agent tooling to be set up before the analysis code. Hooks and continuous integration need a language and a way to run checks, so part of the stack question (open question 6) had to be answered first.

## Decision

The project is written in Python. uv manages the Python version and the dependencies, ruff formats and lints the code, pytest runs the tests.

## Alternatives and why they were dropped

- **Rust.** Raised by the author. The case for it: its compiler rejects whole classes of mistakes before the program runs, which suits a project where the author does not read every line (decision 0012, now in [0027](0027-no-briefs-one-walkthrough-at-the-end.md)). It was not chosen for four reasons. The mistakes this project is most exposed to are statistical and about data (using levels where changes are needed, using figures before they were published, wrong series), and no compiler catches those. The libraries for statistics, charts and pretrained time-series models are far more complete in Python, and LLM providers always publish a Python client while a Rust one is often missing. The assessment's Q&A can address any code, and a course audience is more likely to read Python. And strict type checking plus checks on loaded data give Python a good part of the same protection (see consequences).
- **R or JavaScript.** Dropped because the libraries the project is likely to need (data handling, the LLM provider's client, time-series models if step 6 is built) are most complete in Python, and the author's original outline already assumed Python tools.
- **pip and venv.** Dropped because they do not pin exact versions in a lock file by default. uv writes `uv.lock`, so the author's machine and the continuous integration run install the same versions. uv was also already installed on the author's machine, and it installs Python itself, which was missing.
- **black plus flake8.** Dropped because ruff does both jobs with one tool and one configuration block.
- **pyright instead of mypy in strict mode as the type checker (was 0016).** Dropped by Claude Code: it is written in TypeScript and needs Node.js, a second language runtime to install and explain. mypy in strict mode was accepted by the author on 2026-12-05.
- **ty, the type checker from the makers of ruff and uv (was 0016).** Not evaluated by Claude Code when mypy was chosen. It is newer than mypy, would fit the rest of the toolchain and may be worth a look later.

## Consequences

- To get closer to what Rust's compiler would give, the Python code should carry type annotations checked in strict mode, and data should be checked against an expected shape when it is loaded. Both are part of the pipeline proposed in decision 0013, now in [0027](0027-no-briefs-one-walkthrough-at-the-end.md).
- Where the data is stored and where the briefing is published: locally, in folders git does not track ([minor-decisions.md](minor-decisions.md), 2026-12-06). The LLM that writes the briefing is Claude Opus 5.5, called through Claude Code ([0043](0043-the-briefing-is-written-by-claude-through-claude-code-with-policy-decisions-from-fred-as-evidence.md)).
- If the author prefers another stack, this record is rejected and the hook, the test and the workflow file are the only things to replace.

Updated on 2026-12-06: record 0016 was merged into this one ([0033](0033-how-decisions-are-recorded.md)); the author settled where the data and the briefings are kept (one line in [minor-decisions.md](minor-decisions.md)), and which LLM writes the briefing ([0043](0043-the-briefing-is-written-by-claude-through-claude-code-with-policy-decisions-from-fred-as-evidence.md)).
