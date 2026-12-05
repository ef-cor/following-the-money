---
status: accepted
date: 2026-12-05
proposer: Claude Code
topic: tools
---
# 0016: mypy in strict mode as the type checker

- Decided by: proposed by Claude Code; accepted by the author on 2026-12-05

## Context

Decision [0013](0013-verification-pipeline.md) asks for strict type checking as one of the machine checks but does not name a tool. Claude Code picked mypy while building the pipeline without recording why. The independent review of brief 0001 pointed out that no record gave the alternatives.

## Decision

Types are checked with mypy in strict mode. Strict mode means every function must declare the types it takes and returns, and mypy rejects code where those types do not fit together. It runs in the edit hook, on demand with `uv run mypy`, and in continuous integration.

## Alternatives and why they were dropped

- **pyright.** Dropped because it is written in TypeScript and needs Node.js, either installed separately or downloaded by a wrapper package. That is a second language runtime to install and explain for a project that otherwise needs only Python.
- **ty, the type checker from the makers of ruff and uv.** Not evaluated. It is newer than mypy, and Claude Code did not check its current state before choosing. It would fit the rest of the toolchain and may be worth a look later.
- **No type checker.** Dropped by decision [0013](0013-verification-pipeline.md): the pipeline needs checks that do not depend on a model's judgement.

## Consequences

- All Python in the repository carries type annotations, including tests and hook scripts.
- The `files` setting under `[tool.mypy]` in `pyproject.toml` has to list every folder that holds Python code.
- mypy checks that types fit together. It does not check that a calculation is the right one.
