"""Run the Architect, the Marquee and the Pedagogue as Claude Code without a chat window.

Decision 0036 gives the project four roles. The author is a person. The other
three are agent files in .claude/agents/, and the attention page starts them
when the author sends an item to them (decision 0037). This module turns one
role and one prompt into one answer, by running `claude -p` (print mode: read
the prompt, answer, exit) in the project folder.

What a role run may do is decided here, not left to the agent file alone:

- Only the tools in READ_ONLY_TOOLS. None of them changes a file or runs a command.
- None of the author's connectors (Gmail, Slack, Drive and so on): --strict-mcp-config
  without an --mcp-config loads no MCP server at all.
- Nothing that would ask for permission: --permission-prompts none refuses it.
- The variable FM_ROLE is set, so the project's hooks stay silent (see .claude/hooks/).

The model and effort come from the agent file's front matter, so that file is
the only place they are set.
"""

import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ROOT / ".claude" / "agents"

# The roles that run as agents. The author is a person, and the Builder is the
# main Claude Code session, so neither is listed.
ROLES = ("architect", "marquee", "pedagogue")

# The only tools a role may have: reading the repository and reading the web.
READ_ONLY_TOOLS = ("Read", "Grep", "Glob", "WebSearch", "WebFetch")

# How long a run may take before it counts as failed. An Architect or Marquee
# run at extra-high effort that reads many files takes minutes, not seconds.
TIMEOUT_SECONDS = 15 * 60

# An agent file's front matter: the block between the first two "---" lines.
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)

# The version in an extension folder's name, such as anthropic.claude-code-2.1.335-win32-x64.
EXTENSION_VERSION = re.compile(r"claude-code-(\d+)\.(\d+)\.(\d+)")

# Variables a Claude Code session sets for the programs it starts. A role run
# started from inside a session would inherit them and could behave as that
# session's child; without them it behaves as if started from a plain terminal.
SESSION_VARIABLES = re.compile(
    r"^(CLAUDECODE|CLAUDE_PID|CLAUDE_EFFORT|CLAUDE_CODE_.*|CLAUDE_AGENT_SDK_.*)$"
)


class RoleError(Exception):
    """A role run could not start, failed, or gave no answer. The message says why."""


@dataclass(frozen=True)
class Agent:
    """What the command line needs from one agent file."""

    name: str
    model: str
    effort: str
    tools: tuple[str, ...]


def read_agent(role: str, agents_folder: Path = AGENTS) -> Agent:
    """Read a role's model, effort and tools from the front matter of its agent file.

    Raises ValueError for a role that is not in ROLES, and RoleError when the
    file lacks a property or names a tool that is not in READ_ONLY_TOOLS.
    """
    if role not in ROLES:
        raise ValueError(f"There is no role {role!r}.")
    text = (agents_folder / f"{role}.md").read_text(encoding="utf-8")
    front = FRONT_MATTER.match(text)
    if not front:
        raise RoleError(f"{role}.md has no front matter.")
    properties = {}
    for line in front.group(1).splitlines():
        key, _, value = line.partition(":")
        properties[key.strip()] = value.strip()
    missing = {"model", "effort", "tools"} - properties.keys()
    if missing:
        raise RoleError(f"{role}.md lacks {', '.join(sorted(missing))} in its front matter.")
    tools = tuple(tool.strip() for tool in properties["tools"].split(","))
    not_allowed = set(tools) - set(READ_ONLY_TOOLS)
    if not_allowed:
        raise RoleError(
            f"{role}.md names tools a role may not have: {', '.join(sorted(not_allowed))}."
        )
    return Agent(role, properties["model"], properties["effort"], tools)


def find_claude(environ: dict[str, str] | None = None, home: Path | None = None) -> Path:
    """Return the Claude Code program to run.

    In this order: the path in the variable CLAUDE_BIN; `claude` on the PATH;
    the newest copy bundled with the VS Code extension. The bundled copy moves
    to a new folder with every update of the extension, so it is looked up each
    time rather than stored. Raises RoleError when none is found.
    """
    environ = dict(os.environ) if environ is None else environ
    home = Path.home() if home is None else home
    if environ.get("CLAUDE_BIN"):
        return Path(environ["CLAUDE_BIN"])
    on_path = shutil.which("claude", path=environ.get("PATH"))
    if on_path:
        return Path(on_path)
    bundled = [
        program
        for program in (home / ".vscode" / "extensions").glob(
            "anthropic.claude-code-*/resources/native-binary/*"
        )
        if program.name in ("claude", "claude.exe")
    ]
    if not bundled:
        raise RoleError(
            "Claude Code was not found. Set CLAUDE_BIN to the program's path, "
            "or put `claude` on the PATH (for example with `claude install`)."
        )
    return max(bundled, key=extension_version)


def extension_version(program: Path) -> tuple[int, ...]:
    """The extension version in the program's path as numbers, so 2.1.100 sorts after 2.1.99.

    A path without a version sorts first.
    """
    match = EXTENSION_VERSION.search(str(program))
    return tuple(int(part) for part in match.groups()) if match else ()


def build_command(claude: Path, agent: Agent) -> list[str]:
    """The command line for one role run. The prompt is sent on standard input."""
    tools = ",".join(agent.tools)
    return [
        str(claude),
        "--print",
        "--agent",
        agent.name,
        "--model",
        agent.model,
        "--effort",
        agent.effort,
        # --tools is the only tools the run has; --allowedTools lets it use them
        # without asking, since nobody is there to answer.
        "--tools",
        tools,
        "--allowedTools",
        tools,
        "--strict-mcp-config",
        "--disable-slash-commands",
        "--permission-mode",
        "dontAsk",
        "--permission-prompts",
        "none",
        "--no-session-persistence",
        "--output-format",
        "json",
    ]


def role_environment(role: str, environ: dict[str, str] | None = None) -> dict[str, str]:
    """The variables for a role run: this process's own, minus a parent session's, plus FM_ROLE."""
    environ = dict(os.environ) if environ is None else environ
    clean = {name: value for name, value in environ.items() if not SESSION_VARIABLES.match(name)}
    clean["FM_ROLE"] = role
    return clean


def run_role(
    role: str,
    prompt: str,
    timeout: float = TIMEOUT_SECONDS,
    claude: Path | None = None,
    agents_folder: Path = AGENTS,
) -> str:
    """Run one role on one prompt and return its answer as Markdown text.

    Runs in the project folder, so the role reads the repository and its
    CLAUDE.md. Blocks until the answer arrives; the attention page calls it in a
    background thread. Raises RoleError if the program is missing, the run fails
    or takes longer than `timeout` seconds, or the answer is empty.
    """
    command = build_command(claude or find_claude(), read_agent(role, agents_folder))
    try:
        done = subprocess.run(
            command,
            input=prompt,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            cwd=ROOT,
            env=role_environment(role),
            check=False,
        )
    except FileNotFoundError as error:
        raise RoleError(f"Claude Code is not at {command[0]}.") from error
    except subprocess.TimeoutExpired as error:
        raise RoleError(f"No answer after {timeout / 60:.0f} minutes.") from error
    if done.returncode != 0:
        detail = (done.stderr or done.stdout).strip()[-1000:]
        raise RoleError(f"Claude Code stopped with exit code {done.returncode}: {detail}")
    try:
        result = json.loads(done.stdout)
    except json.JSONDecodeError as error:
        raise RoleError(f"Claude Code's answer was not JSON: {done.stdout[:300]}") from error
    answer = str(result.get("result") or "").strip()
    if result.get("is_error") or not answer:
        raise RoleError(f"Claude Code reported an error: {answer or result.get('subtype')}")
    return answer
