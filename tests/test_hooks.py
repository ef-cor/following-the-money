"""Runs the hook scripts the way Claude Code runs them and checks what they do.

Each hook is a script that reads JSON on standard input and answers with an
exit code: 0 means "nothing to say", 2 means "send my message to the agent".
"""

import json
import os
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).parent.parent
HOOKS = PROJECT / ".claude" / "hooks"


def run_hook(
    script: str, payload: dict[str, object], project: Path, role: str = ""
) -> subprocess.CompletedProcess[str]:
    """Run one hook script with the given JSON on standard input.

    With a role, FM_ROLE is set, as in a run the attention page starts (tools/roles.py).
    """
    env = {name: value for name, value in os.environ.items() if name != "FM_ROLE"}
    env["CLAUDE_PROJECT_DIR"] = str(project)
    if role:
        env["FM_ROLE"] = role
    return subprocess.run(
        [sys.executable, str(HOOKS / script)],
        input=json.dumps(payload),
        env=env,
        check=False,
        capture_output=True,
        text=True,
    )


def format_hook(path: Path) -> subprocess.CompletedProcess[str]:
    """Run the format hook as if the agent had just edited the file at path."""
    return run_hook("format_python.py", {"tool_input": {"file_path": str(path)}}, PROJECT)


def test_format_hook_ignores_files_that_are_not_python(tmp_path: Path) -> None:
    note = tmp_path / "note.md"
    note.write_text("x = [1,2]\n", encoding="utf-8")
    assert format_hook(note).returncode == 0
    assert note.read_text(encoding="utf-8") == "x = [1,2]\n"


def test_format_hook_reformats_and_stays_silent_on_correct_code(tmp_path: Path) -> None:
    code = tmp_path / "ok.py"
    code.write_text("x: list[int] = [1,2,\n   3]\n", encoding="utf-8")
    assert format_hook(code).returncode == 0
    assert code.read_text(encoding="utf-8") == "x: list[int] = [1, 2, 3]\n"


def test_format_hook_reports_a_type_error(tmp_path: Path) -> None:
    code = tmp_path / "wrong_type.py"
    code.write_text("def one() -> str:\n    return 1\n", encoding="utf-8")
    result = format_hook(code)
    assert result.returncode == 2
    assert "Incompatible return value type" in result.stderr


def test_format_hook_reports_an_unused_import_and_keeps_it(tmp_path: Path) -> None:
    code = tmp_path / "unused.py"
    code.write_text("import json\n", encoding="utf-8")
    result = format_hook(code)
    assert result.returncode == 2
    assert "F401" in result.stderr
    assert code.read_text(encoding="utf-8") == "import json\n"


def git(repo: Path, *args: str, when: str = "") -> None:
    """Run a git command in a scratch repository, optionally pretending it is another time."""
    env = {**os.environ}
    if when:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = when
    identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    subprocess.run(
        ["git", "-C", str(repo), *identity, *args], check=True, capture_output=True, env=env
    )


def repo_with_old_commit(tmp_path: Path) -> Path:
    """Make a scratch repository whose only commit is dated in the year 2020."""
    git(tmp_path, "init")
    (tmp_path / "a.txt").write_text("first\n", encoding="utf-8")
    git(tmp_path, "add", "a.txt")
    git(tmp_path, "commit", "-m", "first", when="2020-01-01T12:00:00")
    return tmp_path


def test_commit_hook_is_silent_when_nothing_changed(tmp_path: Path) -> None:
    repo = repo_with_old_commit(tmp_path)
    assert run_hook("remind_commit.py", {}, repo).returncode == 0


def test_commit_hook_reminds_once_about_old_uncommitted_work(tmp_path: Path) -> None:
    repo = repo_with_old_commit(tmp_path)
    (repo / "new").mkdir()
    (repo / "new" / "b.txt").write_text("b\n", encoding="utf-8")
    (repo / "new" / "c.txt").write_text("c\n", encoding="utf-8")

    first = run_hook("remind_commit.py", {}, repo)
    assert first.returncode == 2
    assert "2 file(s)" in first.stderr

    # Straight afterwards it must stay silent, or it would nag after every turn.
    assert run_hook("remind_commit.py", {}, repo).returncode == 0


def test_commit_hook_is_silent_when_the_last_commit_is_recent(tmp_path: Path) -> None:
    git(tmp_path, "init")
    (tmp_path / "a.txt").write_text("first\n", encoding="utf-8")
    git(tmp_path, "add", "a.txt")
    git(tmp_path, "commit", "-m", "first")  # dated now, so under an hour old
    (tmp_path / "b.txt").write_text("b\n", encoding="utf-8")
    # There is uncommitted work, but the hour since the last commit has not passed.
    assert run_hook("remind_commit.py", {}, tmp_path).returncode == 0


def test_commit_hook_lets_the_agent_stop_after_a_reminder(tmp_path: Path) -> None:
    repo = repo_with_old_commit(tmp_path)
    (repo / "b.txt").write_text("b\n", encoding="utf-8")
    assert run_hook("remind_commit.py", {"stop_hook_active": True}, repo).returncode == 0


def write_answers(project: Path, answers: dict[str, object]) -> None:
    """Write an attention file with one item and the given answers."""
    (project / "author").mkdir()
    item = {"id": "push", "kind": "action", "title": "Push to GitHub", "body": ""}
    data = {"items": [item], "answers": answers}
    (project / "author" / "attention.json").write_text(json.dumps(data), encoding="utf-8")


def test_answers_hook_passes_on_an_answer_not_yet_handled(tmp_path: Path) -> None:
    write_answers(tmp_path, {"push": {"choice": "Push now", "text": "", "handled": False}})
    result = run_hook("new_answers.py", {"prompt": "hi"}, tmp_path)
    assert result.returncode == 0
    assert "push (Push to GitHub): Push now" in result.stdout


def test_answers_hook_says_an_open_question_needs_a_record(tmp_path: Path) -> None:
    write_answers(tmp_path, {"question-12": {"choice": "", "text": "One month.", "handled": False}})
    result = run_hook("new_answers.py", {"prompt": "hi"}, tmp_path)
    assert "question-12 (open question 12 in knowledge/open-questions.md" in result.stdout
    assert "needs a decision record" in result.stdout


def test_answers_hook_is_silent_once_answers_are_handled(tmp_path: Path) -> None:
    write_answers(tmp_path, {"push": {"choice": "Push now", "text": "", "handled": True}})
    assert run_hook("new_answers.py", {"prompt": "hi"}, tmp_path).stdout == ""


def test_answers_hook_is_silent_without_an_attention_file(tmp_path: Path) -> None:
    result = run_hook("new_answers.py", {"prompt": "hi"}, tmp_path)
    assert (result.returncode, result.stdout) == (0, "")


def test_hooks_stay_silent_in_a_role_run(tmp_path: Path) -> None:
    # A role run started by the attention page sets FM_ROLE (tools/roles.py). Each
    # hook below would speak without it, as the tests above show.
    write_answers(tmp_path, {"push": {"choice": "Push now", "text": "", "handled": False}})
    answers = run_hook("new_answers.py", {"prompt": "hi"}, tmp_path, role="architect")
    assert (answers.returncode, answers.stdout) == (0, "")

    (tmp_path / "repo").mkdir()
    repo = repo_with_old_commit(tmp_path / "repo")
    (repo / "b.txt").write_text("b\n", encoding="utf-8")
    assert run_hook("remind_commit.py", {}, repo, role="marquee").returncode == 0

    code = tmp_path / "ugly.py"
    code.write_text("x = [1,2]\n", encoding="utf-8")
    edit: dict[str, object] = {"tool_input": {"file_path": str(code)}}
    assert run_hook("format_python.py", edit, PROJECT, role="pedagogue").returncode == 0
    assert code.read_text(encoding="utf-8") == "x = [1,2]\n", "the format hook did nothing"


def test_answers_hook_passes_on_ideas_with_the_go_ahead(tmp_path: Path) -> None:
    (tmp_path / "author").mkdir()
    built = {"id": "idea-1", "kind": "idea", "title": "Briefing", "stage": "build"}
    taken = {"id": "idea-2", "kind": "idea", "title": "Old", "stage": "build", "picked_up": True}
    planning = {"id": "idea-3", "kind": "idea", "title": "Figures", "stage": "architect"}
    data = {"items": [built, taken, planning], "answers": {}}
    (tmp_path / "author" / "attention.json").write_text(json.dumps(data), encoding="utf-8")
    result = run_hook("new_answers.py", {"prompt": "hi"}, tmp_path)
    assert "go-ahead to build 1 idea(s)" in result.stdout
    assert "- idea-1: Briefing" in result.stdout
    assert "idea-2" not in result.stdout and "idea-3" not in result.stdout
