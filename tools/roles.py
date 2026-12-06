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

The run's output is read as it arrives (stream-json: one JSON event per line),
so that the page can show what the role is doing while it works: each file it
reads and each search it makes is passed to `on_activity` as a short sentence.
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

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
        # One JSON event per line as the run goes, so its progress can be shown.
        # Print mode needs --verbose for this format.
        "--output-format",
        "stream-json",
        "--verbose",
    ]


def role_environment(role: str, environ: dict[str, str] | None = None) -> dict[str, str]:
    """The variables for a role run: this process's own, minus a parent session's, plus FM_ROLE."""
    environ = dict(os.environ) if environ is None else environ
    clean = {name: value for name, value in environ.items() if not SESSION_VARIABLES.match(name)}
    clean["FM_ROLE"] = role
    return clean


def describe_tool(name: str, tool_input: dict[str, Any]) -> str:
    """One short sentence for the page saying what a tool call does, such as "Reading model.py".

    Paths are shortened to the part inside the project, so the page does not show
    the folder the project happens to live in.
    """

    def short(path: object) -> str:
        text = str(path or "")
        for prefix in (str(ROOT) + os.sep, str(ROOT).replace("\\", "/") + "/"):
            if text.lower().startswith(prefix.lower()):
                return text[len(prefix) :]
        return text

    if name == "Read":
        return f"Reading {short(tool_input.get('file_path'))}"
    if name == "Grep":
        where = short(tool_input.get("path")) or "the project"
        return f"Searching {where} for “{tool_input.get('pattern', '')}”"
    if name == "Glob":
        return f"Listing files matching {tool_input.get('pattern', '')}"
    if name == "WebSearch":
        return f"Searching the web for “{tool_input.get('query', '')}”"
    if name == "WebFetch":
        return f"Reading the web page {tool_input.get('url', '')}"
    return f"Using {name}"


def read_stream(lines: Iterable[str], on_activity: Callable[[str], None] | None = None) -> str:
    """Read a run's stream-json output and return its answer.

    Every tool call on the way is passed to `on_activity` as a sentence from
    describe_tool. The answer is the `result` of the last event of type "result".
    Lines that are not JSON are skipped (the program may print a warning).
    Raises RoleError when there is no result event, or it reports an error or
    an empty answer.
    """
    result: dict[str, Any] | None = None
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        if event.get("type") == "result":
            result = event
        elif event.get("type") == "assistant" and on_activity is not None:
            for part in event.get("message", {}).get("content", []):
                if isinstance(part, dict) and part.get("type") == "tool_use":
                    on_activity(describe_tool(str(part.get("name")), part.get("input") or {}))
    if result is None:
        raise RoleError("Claude Code ended without an answer.")
    answer = str(result.get("result") or "").strip()
    if result.get("is_error") or not answer:
        raise RoleError(f"Claude Code reported an error: {answer or result.get('subtype')}")
    return answer


def run_role(
    role: str,
    prompt: str,
    timeout: float = TIMEOUT_SECONDS,
    claude: Path | None = None,
    agents_folder: Path = AGENTS,
    on_activity: Callable[[str], None] | None = None,
) -> str:
    """Run one role on one prompt and return its answer as Markdown text.

    Runs in the project folder, so the role reads the repository and its
    CLAUDE.md. Blocks until the answer arrives; the attention page calls it in a
    background thread. `on_activity` receives a sentence for each tool call while
    the run goes (see read_stream). Raises RoleError if the program is missing,
    the run fails or takes longer than `timeout` seconds, or the answer is empty.
    """
    command = build_command(claude or find_claude(), read_agent(role, agents_folder))
    # Error messages go to a file rather than a pipe: a pipe nobody reads while
    # the output is being read could fill up and stall the run.
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace") as errors:
        try:
            process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=errors,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=ROOT,
                env=role_environment(role),
            )
        except FileNotFoundError as error:
            raise RoleError(f"Claude Code is not at {command[0]}.") from error
        timed_out = threading.Event()

        def stop() -> None:
            timed_out.set()
            process.kill()

        timer = threading.Timer(timeout, stop)
        timer.start()
        output: list[str] = []  # every line, for the error message if the run fails

        def lines(stream: Iterable[str]) -> Iterable[str]:
            for line in stream:
                output.append(line)
                yield line

        answer, problem = "", None
        try:
            if process.stdin is None or process.stdout is None:
                raise RoleError("Claude Code was started without its input and output.")
            try:
                process.stdin.write(prompt)
                process.stdin.close()
            except OSError:
                pass  # the program ended early; its exit code below says why
            try:
                answer = read_stream(lines(process.stdout), on_activity)
            except RoleError as error:
                problem = error
            process.wait()
        finally:
            timer.cancel()
        # The most basic failure first: a timeout or a crash explains a missing answer.
        if timed_out.is_set():
            raise RoleError(f"No answer after {timeout / 60:.0f} minutes.")
        if process.returncode != 0:
            errors.seek(0)
            detail = (errors.read() or "".join(output)).strip()[-1000:]
            raise RoleError(f"Claude Code stopped with exit code {process.returncode}: {detail}")
        if problem is not None:
            raise problem
        return answer
