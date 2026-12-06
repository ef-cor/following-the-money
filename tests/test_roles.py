"""Tests for tools/roles.py, which runs the Architect, the Marquee and the Pedagogue.

No test starts Claude Code. Where a run is needed, a small Python script takes
its place: it reads the prompt and prints the JSON events that `claude -p` would print.
"""

import os
import sys
from pathlib import Path

import pytest
import roles  # found through pytest's pythonpath setting in pyproject.toml


def write_agent(folder: Path, role: str, tools: str) -> None:
    """Write a minimal agent file for the given role with the given tools."""
    folder.mkdir(parents=True, exist_ok=True)
    front = f"---\nname: {role}\ntools: {tools}\nmodel: claude-opus-5-5\neffort: high\n---\n"
    (folder / f"{role}.md").write_text(front + "You are a test.\n", encoding="utf-8")


def test_the_real_agent_files_give_only_read_only_tools() -> None:
    for role in roles.ROLES:
        agent = roles.read_agent(role)
        assert set(agent.tools) <= set(roles.READ_ONLY_TOOLS), role
        assert agent.model == "claude-opus-5-5", role
    # The reviewers' fixed model and effort (decision 0028), which the plan gives these two roles.
    assert roles.read_agent("architect").effort == "xhigh"
    assert roles.read_agent("marquee").effort == "xhigh"


def test_an_agent_file_with_a_tool_that_writes_is_refused(tmp_path: Path) -> None:
    write_agent(tmp_path, "architect", "Read, Edit")
    with pytest.raises(roles.RoleError, match="Edit"):
        roles.read_agent("architect", tmp_path)


def test_an_unknown_role_is_refused() -> None:
    with pytest.raises(ValueError):
        roles.read_agent("builder")


def bundled_claude(home: Path, version: str) -> Path:
    """Make an empty stand-in for the program bundled with one extension version."""
    folder = home / ".vscode" / "extensions" / f"anthropic.claude-code-{version}-win32-x64"
    program = folder / "resources" / "native-binary" / "claude.exe"
    program.parent.mkdir(parents=True)
    program.write_text("", encoding="utf-8")
    return program


def test_claude_is_found_in_the_documented_order(tmp_path: Path) -> None:
    explicit = tmp_path / "my-claude"
    assert roles.find_claude({"CLAUDE_BIN": str(explicit)}, tmp_path) == explicit

    bundled_claude(tmp_path, "2.1.99")
    newest = bundled_claude(tmp_path, "2.1.100")
    # An empty PATH, so a `claude` installed on this machine is not found first.
    assert roles.find_claude({"PATH": ""}, tmp_path) == newest, "2.1.100 is newer than 2.1.99"


def test_a_missing_claude_is_reported(tmp_path: Path) -> None:
    with pytest.raises(roles.RoleError, match="not found"):
        roles.find_claude({"PATH": ""}, tmp_path)


def test_the_command_gives_no_way_to_write_or_reach_connectors() -> None:
    command = roles.build_command(Path("claude"), roles.read_agent("pedagogue"))
    tools = command[command.index("--tools") + 1].split(",")
    assert set(tools) <= set(roles.READ_ONLY_TOOLS)
    assert command[command.index("--allowedTools") + 1].split(",") == tools
    assert "--strict-mcp-config" in command
    assert command[command.index("--permission-prompts") + 1] == "none"
    assert command[command.index("--model") + 1] == "claude-opus-5-5"
    assert command[command.index("--output-format") + 1] == "stream-json"
    assert "--verbose" in command, "print mode streams only with --verbose"


def test_a_role_run_drops_the_parent_session_and_sets_fm_role() -> None:
    parent = {"PATH": "/bin", "CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "x", "CLAUDE_BIN": "c"}
    assert roles.role_environment("marquee", parent) == {
        "PATH": "/bin",
        "CLAUDE_BIN": "c",
        "FM_ROLE": "marquee",
    }


FAKE_CLAUDE = """
import json, os, sys, time
prompt = sys.stdin.read()
mode = os.environ.get("FAKE_MODE", "ok")
if mode == "slow":
    time.sleep(10)
if mode == "crash":
    print("something broke", file=sys.stderr)
    sys.exit(3)
print("a warning that is not JSON")
read = {"type": "tool_use", "name": "Read", "input": {"file_path": "CLAUDE.md"}}
print(json.dumps({"type": "assistant", "message": {"content": [read]}}), flush=True)
if mode == "silent":
    sys.exit(0)
error = mode == "error"
answer = "" if error else os.environ["FM_ROLE"] + " read: " + prompt
print(json.dumps({"type": "result", "is_error": error, "result": answer, "subtype": "success"}))
"""


@pytest.fixture
def fake_claude(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Make run_role start the fake script instead of Claude Code."""
    script = tmp_path / "fake_claude.py"
    script.write_text(FAKE_CLAUDE, encoding="utf-8")
    monkeypatch.setattr(roles, "build_command", lambda claude, agent: [sys.executable, str(script)])


@pytest.mark.usefixtures("fake_claude")
def test_a_run_returns_the_answer_runs_as_the_role_and_reports_its_steps() -> None:
    steps: list[str] = []
    answer = roles.run_role(
        "architect", "the idea", claude=Path("unused"), on_activity=steps.append
    )
    assert answer == "architect read: the idea"
    assert steps == ["Reading CLAUDE.md"], "each tool call is reported while the run goes"


def test_tool_calls_are_described_in_words_with_paths_inside_the_project() -> None:
    inside = str(roles.ROOT / "following_money" / "model.py")
    assert roles.describe_tool("Read", {"file_path": inside}) == (
        f"Reading following_money{os.sep}model.py"
    )
    assert roles.describe_tool("WebSearch", {"query": "M2"}) == "Searching the web for “M2”"
    assert roles.describe_tool("Grep", {"pattern": "alpha"}) == "Searching the project for “alpha”"
    assert roles.describe_tool("Other", {}) == "Using Other"


def test_the_answer_is_the_last_result_event() -> None:
    lines = [
        "not json",
        '{"type": "system", "subtype": "init"}',
        '{"type": "result", "is_error": false, "result": " The plan. "}',
    ]
    assert roles.read_stream(lines) == "The plan."
    with pytest.raises(roles.RoleError, match="without an answer"):
        roles.read_stream(lines[:2])


@pytest.mark.usefixtures("fake_claude")
@pytest.mark.parametrize(
    ("mode", "message"),
    [
        ("crash", "exit code 3: something broke"),
        ("error", "reported an error"),
        ("silent", "without an answer"),
        ("slow", "No answer"),
    ],
)
def test_a_failed_run_raises_role_error(
    mode: str, message: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FAKE_MODE", mode)
    with pytest.raises(roles.RoleError, match=message):
        roles.run_role("marquee", "the plan", timeout=2, claude=Path("unused"))
