# Sources

Everything used in this project that was not created in it, with its licence. The course requires this; nothing external is used before it has a row here. The `add-source` skill describes the procedure.

## Data

None yet.

| Name | Provider | Identifier | Frequency | First date | Publication delay | Licence or terms | URL | Checked on |
|---|---|---|---|---|---|---|---|---|

## Models, libraries and code

Licences for ruff, pytest, mypy and the packages they depend on were read from the metadata of the installed packages on 2026-12-05. The licences for uv and Python are as stated by their projects and were not re-checked. "Not confirmed" means nobody looked it up.

| Name | By | Version | Licence | URL | Used for |
|---|---|---|---|---|---|
| uv | Astral | 0.12.3 | MIT or Apache-2.0 | https://github.com/astral-sh/uv | Installing Python and the project's dependencies |
| ruff | Astral | 0.17.6 | MIT | https://github.com/astral-sh/ruff | Formatting and linting Python code |
| pytest | pytest-dev | 9.2.0 | MIT | https://github.com/pytest-dev/pytest | Running the tests |
| mypy | The mypy project | 2.4.1 | MIT | https://github.com/python/mypy | Checking that the types in the code fit together |
| Python (CPython) | Python Software Foundation | 3.14 | PSF License 2.0 | https://www.python.org | The language everything is written in; installed by uv |
| actions/checkout | GitHub | v4 | not confirmed | https://github.com/actions/checkout | Fetching the code in continuous integration |
| astral-sh/setup-uv | Astral | v5 | not confirmed | https://github.com/astral-sh/setup-uv | Installing uv in continuous integration |
| Claude Code | Anthropic | not confirmed (used as the VS Code extension) | Proprietary: "© Anthropic PBC. All rights reserved. Use is subject to Anthropic's Commercial Terms of Service" (its LICENSE.md, read 2026-12-05) | https://github.com/anthropics/claude-code | The coding agent that writes most of the code and documents; each session is declared in `knowledge/ai-usage.md` |
| Claude Opus 5.5 | Anthropic | `claude-opus-5-5` | not confirmed (Anthropic's terms for the account in use) | https://www.anthropic.com | The model behind most Claude Code sessions, and the fixed model of the reviewer subagents ([0019](decisions/0019-reviewers-run-on-claude-opus-5-5-at-extra-high-effort.md)) |
| Claude Fable 5.2 | Anthropic | `claude-fable-5-2` | not confirmed (Anthropic's terms for the account in use) | https://www.anthropic.com | The model behind the first Claude Code session |
| Claude Haiku 5.5 | Anthropic | `claude-haiku-5-5` | not confirmed (Anthropic's terms for the account in use) | https://www.anthropic.com | A `claude-code-guide` subagent in the third session |
| Obsidian | Obsidian | not confirmed (1.9 or later is needed for the live index) | Proprietary, and "free for all purposes, including personal, commercial, and non-profit use" (https://obsidian.md/license, read 2026-12-05) | https://obsidian.md | The author's reader for the knowledge repo, and the live index `knowledge/decisions/index.base` ([0031](decisions/0031-the-knowledge-repo-is-read-in-obsidian-with-a-live-index.md)). Not needed to run or test the project |

The three Python tools bring ten further packages with them. Their exact versions are in `uv.lock`. Licences, from the installed metadata: ast-serialize, iniconfig, librt, mypy-extensions and pluggy are MIT; colorama is BSD; pygments is BSD-2-Clause; packaging is Apache-2.0 or BSD-2-Clause; pathspec is MPL-2.0; typing-extensions is PSF-2.0.

## Course material

The files in `docs/` other than the author's own outline are the assessment brief and example case studies provided by the lecturer of MPMD2.3 Emerging Technologies and AI.
