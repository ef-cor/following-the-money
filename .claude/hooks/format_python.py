"""Hook that runs after the agent edits a file: lint, format and type-check it if it is Python.

Claude Code passes a description of the edit as JSON on standard input.
Exit code 2 sends the text on standard error back to the agent, so it sees
any problem the tools could not fix by themselves and corrects it.
"""

import json
import os
import subprocess
import sys

edit = json.load(sys.stdin)
path = edit.get("tool_input", {}).get("file_path", "")

# The attention page sets FM_ROLE when it starts a role (tools/roles.py, decision
# 0036). Roles have no tools that edit files, so this only guards against a mistake.
if os.environ.get("FM_ROLE") or not path.endswith(".py"):
    sys.exit(0)

# mypy reads its settings from pyproject.toml in the folder it runs in, so run
# every tool from the project folder.
project = os.environ.get("CLAUDE_PROJECT_DIR", ".")


def run(*command: str) -> subprocess.CompletedProcess[str]:
    """Run one tool on the edited file and return its result without raising on failure."""
    return subprocess.run(
        [*command, path], check=False, capture_output=True, text=True, cwd=project
    )


results = [
    # F401 is "imported but unused". Without --unfixable, ruff would silently delete
    # an import the agent has just added and is about to use in its next edit.
    run("ruff", "check", "--fix", "--unfixable", "F401"),
    run("ruff", "format"),
    run("mypy"),
]

# Tools print findings on standard output but their own failures (a file they
# cannot read, a broken setting) on standard error, so pass on both.
problems = [result.stdout + result.stderr for result in results if result.returncode != 0]
if problems:
    print("\n".join(problems), file=sys.stderr)
    sys.exit(2)
