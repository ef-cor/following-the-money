---
status: accepted
date: 2026-12-05
proposer: Claude Code
topic: tools
---
# 0037: The attention page runs the roles as Claude Code without a chat window

- Decided by: proposed by Claude Code, in the plan the author approved on 2026-12-05. Accepted by the author as a decision of its own on 2026-12-06.

## Context

Decision [0036](0036-work-moves-through-four-roles-and-the-author-routes-every-step.md) wants every stage on a web page: when the author sends an idea to the Architect, the plan should appear on the page. Something has to start the agents.

## Decision

The page's server, `tools/attention_app.py`, runs the Architect, the Marquee and the Pedagogue through `tools/roles.py`. That module starts `claude -p` (print mode: read the prompt, answer, exit) in the project folder with the role's agent file from `.claude/agents/`. Each run:

- has only reading tools (Read, Grep, Glob, WebSearch, WebFetch), no connectors, and no way to ask for permission;
- takes its model and effort from the agent file:
  - the Architect and the Marquee: Claude Opus 5.5 at extra-high effort, like the reviewers ([0028](0028-reviews-run-on-results-and-once-at-the-end.md));
  - the Pedagogue: Claude Opus 5.5 at high effort, because it answers many questions and speed matters;
- sets the variable `FM_ROLE`, so that the project's hooks stay silent;
- runs in a background thread with a 15-minute limit. A failure shows on the page with a retry button.

The server refuses requests addressed to any host name other than `127.0.0.1` or `localhost`, and POST requests that are not JSON or that come from another web site. This stops a web page open in the browser from starting a role run.

Checked by hand on 2026-12-05:

- `--agent` loads the agent file;
- a run started from inside a Claude Code session works;
- the answers hook prints nothing when `FM_ROLE` is set, and prints the answer when it is not.

## Alternatives and why they were dropped

All reasons are Claude Code's.

- **The main chat session starts the roles** when the author's answer arrives through the answers hook. This needs no new code to run agents, but every step would wait until the author sends a message in the chat, which is not what 0036 asks for.
- **The Claude API, called from the server.** It needs an API key with its own billing, and the roles would need file-reading tools written for them. Claude Code already has those tools.
- **A workflow script or the Claude Agent SDK.** More machinery than one call to a program per run.

## Consequences

- Each run uses the author's Claude account. At extra-high effort a run can take minutes.
- The roles only work while the page's server is running.
- The bundled program's path changes with every update of the VS Code extension. The server looks it up each time, and the variable `CLAUDE_BIN` overrides it.
- A role can read web pages, which may contain instructions. It cannot change files or reach connectors, and the repository is public.
