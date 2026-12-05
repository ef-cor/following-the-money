"""Hook that runs when the agent finishes its turn: remind it to commit its work.

Claude Code passes a description of the stop as JSON on standard input.
If there are uncommitted changes and the last commit is more than an hour old,
the hook exits with code 2. That stops the agent from ending its turn and sends
the text on standard error back to it. The agent then commits work that is
finished and verified, or says on the attention list what is left uncommitted
and why (decision 0023). The hook itself never commits.

To avoid nagging, the reminder is given at most once every 30 minutes. The time
of the last reminder is kept in a file inside .git, so it is never committed.
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

COMMIT_AGE_LIMIT = 60 * 60  # seconds since the last commit before a reminder is given
REMINDER_GAP = 30 * 60  # seconds that must pass between two reminders

stop = json.load(sys.stdin)

# The attention page sets FM_ROLE when it starts a role (tools/roles.py, decision
# 0036). A role only reads and answers, so a reminder to commit is not for it.
if os.environ.get("FM_ROLE"):
    sys.exit(0)

# True when the agent is already carrying on because of this hook. Stopping must
# then be allowed, or the agent and the hook would loop forever.
if stop.get("stop_hook_active"):
    sys.exit(0)

project = os.environ.get("CLAUDE_PROJECT_DIR", ".")


def git(*args: str) -> str:
    """Run a git command in the project folder and return what it printed.

    Returns nothing if git is not installed, which the code below treats the
    same as "no changes", so the hook stays silent instead of crashing.
    """
    try:
        result = subprocess.run(
            ["git", "-C", project, *args], check=False, capture_output=True, text=True
        )
    except FileNotFoundError:
        return ""
    return result.stdout.strip()


# --untracked-files=all lists every new file by itself. Without it git shows a
# new folder as one line, and the count below would be too low.
changed = git("status", "--porcelain", "--untracked-files=all").splitlines()
if not changed:
    sys.exit(0)

# %ct is the commit time in seconds since 1970. Empty if there are no commits yet,
# which counts as old.
last_commit = git("log", "-1", "--format=%ct")
commit_age = time.time() - int(last_commit) if last_commit else COMMIT_AGE_LIMIT
if commit_age < COMMIT_AGE_LIMIT:
    sys.exit(0)

marker = Path(git("rev-parse", "--absolute-git-dir")) / "claude-commit-reminder"
if marker.exists() and time.time() - marker.stat().st_mtime < REMINDER_GAP:
    sys.exit(0)
marker.touch()

if last_commit:
    since = f"the last commit was {int(commit_age // 60)} minutes ago"
else:
    since = "there are no commits yet"

print(
    f"Uncommitted changes in {len(changed)} file(s), and {since}. "
    "Before ending your turn: commit each piece of work that is finished and has passed "
    "the verification pipeline, one commit per piece with a message saying what and why. "
    "Leave everything else uncommitted, including work that waits for the author's "
    "answer, and say on the attention list (author/attention.json) what it is and why. Do not start new work "
    "because of this reminder. Never commit author/ and never push (decision 0023).",
    file=sys.stderr,
)
sys.exit(2)
