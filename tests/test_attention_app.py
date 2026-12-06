"""Tests for the attention pages' server, tools/attention_app.py (decisions 0029, 0036, 0038).

Every test works on scratch files, except the last, which checks the author's
real author/attention.json when it exists. No test starts Claude Code: role runs
use a stand-in that answers at once.
"""

import json
import threading
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Any

import attention_app  # found through pytest's pythonpath setting in pyproject.toml
import pytest

PROJECT = Path(__file__).parent.parent

# Talks to the test server directly, ignoring any proxy set on this machine.
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def write_record(folder: Path, name: str, status: str) -> None:
    """Write a minimal decision record with the given status."""
    folder.mkdir(parents=True, exist_ok=True)
    front = f"---\nstatus: {status}\ndate: 2026-12-05\nproposer: author\ntopic: process\n---\n"
    text = f"{front}# {name[:4]}: A title\n\n- Decided by: author\n\n## Decision\n\nDo it.\n"
    (folder / name).write_text(text, encoding="utf-8")


@pytest.fixture
def files(tmp_path: Path) -> tuple[Path, Path]:
    """A decisions folder with one accepted and one proposed record, and an attention
    file with one item. Returns (attention file, decisions folder)."""
    decisions = tmp_path / "decisions"
    write_record(decisions, "0001-old.md", "accepted")
    write_record(decisions, "0002-new.md", "proposed")
    attention = tmp_path / "author" / "attention.json"
    item = {"id": "push", "kind": "action", "title": "Push", "body": "Push it.", "options": ["Now"]}
    attention_app.write_attention({"items": [item], "answers": {}}, attention)
    return attention, decisions


def idea(attention: Path, item_id: str) -> dict[str, Any]:
    """The idea with this id as the attention file holds it now."""
    return attention_app.find_idea(attention_app.read_attention(attention), item_id)


# ---------- the Builder's items and proposed decisions ----------


def test_only_proposed_records_are_waiting(files: tuple[Path, Path]) -> None:
    _, decisions = files
    waiting = attention_app.proposed_decisions(decisions)
    assert [item["id"] for item in waiting] == ["decision-0002"]
    assert waiting[0]["title"] == "0002: A title"
    assert waiting[0]["body"].startswith("# 0002"), "the page shows the record without front matter"


def test_an_answer_is_saved_as_not_yet_handled(files: tuple[Path, Path]) -> None:
    attention, decisions = files
    attention_app.save_answer("push", "Now", "  go ahead ", attention, decisions)
    saved = json.loads(attention.read_text(encoding="utf-8"))["answers"]["push"]
    assert (saved["choice"], saved["text"], saved["handled"]) == ("Now", "go ahead", False)


def test_a_proposed_decision_can_be_answered(files: tuple[Path, Path]) -> None:
    attention, decisions = files
    attention_app.save_answer("decision-0002", "Accept", "", attention, decisions)
    assert "decision-0002" in attention_app.read_attention(attention)["answers"]


def test_answers_to_unknown_items_and_empty_answers_are_refused(files: tuple[Path, Path]) -> None:
    attention, decisions = files
    with pytest.raises(ValueError):
        attention_app.save_answer("no-such-item", "Now", "", attention, decisions)
    with pytest.raises(ValueError):
        # An accepted record is no longer waiting, so it cannot be answered.
        attention_app.save_answer("decision-0001", "Accept", "", attention, decisions)
    with pytest.raises(ValueError):
        attention_app.save_answer("push", "", "   ", attention, decisions)
    new = attention_app.create_idea("An idea", "", attention)
    with pytest.raises(ValueError):
        # Ideas move with move(), not with answers.
        attention_app.save_answer(new["id"], "Go ahead", "", attention, decisions)


# ---------- ideas and the author's moves (decision 0036) ----------


def test_a_new_idea_starts_with_the_author(files: tuple[Path, Path]) -> None:
    attention, _ = files
    first = attention_app.create_idea("  Briefing  ", " Write it. ", attention)
    second = attention_app.create_idea("Figures", "", attention)
    assert first["id"] != second["id"], "two ideas in the same second get different ids"
    saved = idea(attention, first["id"])
    assert (saved["title"], saved["body"], saved["stage"], saved["from"]) == (
        "Briefing",
        "Write it.",
        "author",
        "author",
    )
    with pytest.raises(ValueError):
        attention_app.create_idea("   ", "no title", attention)


def test_the_architect_is_reached_only_through_the_author_and_leads_only_to_the_marquee() -> None:
    architect_moves = set(attention_app.MOVES["architect"].values())
    assert architect_moves == {"marquee", "architect", "dropped"}, "no way to build from here"
    for stage in ("build", "done", "dropped"):
        assert attention_app.MOVES[stage] == {}, f"the author cannot move an idea at {stage}"


def test_a_move_records_the_author_and_starts_the_stage_role(files: tuple[Path, Path]) -> None:
    attention, _ = files
    new = attention_app.create_idea("Briefing", "", attention)
    moved = attention_app.move(new["id"], "Send to Architect", " use the model ", attention)
    assert moved["stage"] == "architect"
    assert moved["thread"][-1]["action"] == "Send to Architect"
    assert moved["thread"][-1]["text"] == "use the model"
    assert moved["run"]["role"] == "architect"
    assert moved["run"]["status"] == "running"
    assert idea(attention, new["id"]) == moved, "the move is saved"


def test_the_go_ahead_waits_for_the_builder(files: tuple[Path, Path]) -> None:
    attention, _ = files
    new = attention_app.create_idea("Small fix", "", attention)
    moved = attention_app.move(new["id"], "Go ahead", "", attention)
    assert (moved["stage"], moved["run"], moved["picked_up"], moved["done"]) == (
        "build",
        None,
        False,
        False,
    )


@pytest.mark.parametrize(
    ("setup", "action", "comment", "message"),
    [
        ([], "Revise", "x", "not possible at the author stage"),
        (["Send to Architect", "finish"], "Go ahead", "", "not possible at the architect stage"),
        (["Send to Architect", "finish"], "Revise", "  ", "Write a comment"),
        (["Send to Architect"], "Send to Marquee", "", "still working"),
        (["Send to Architect", "finish"], "Retry", "", "no failed run"),
        (["Drop"], "Send to Architect", "", "not possible at the dropped stage"),
    ],
)
def test_moves_the_stage_does_not_offer_are_refused(
    files: tuple[Path, Path], setup: list[str], action: str, comment: str, message: str
) -> None:
    attention, _ = files
    item_id = attention_app.create_idea("Briefing", "", attention)["id"]
    for step in setup:
        if step == "finish":
            run = idea(attention, item_id)["run"]
            attention_app.finish_run(item_id, run["id"], "A plan.", "", attention)
        else:
            attention_app.move(item_id, step, "", attention)
    with pytest.raises(ValueError, match=message):
        attention_app.move(item_id, action, comment, attention)


def test_a_role_answer_lands_in_the_thread_with_the_verdict(files: tuple[Path, Path]) -> None:
    attention, _ = files
    item_id = attention_app.create_idea("Briefing", "Write it.", attention)["id"]
    moved = attention_app.move(item_id, "Send to Marquee", "", attention)
    prompts: list[tuple[str, str]] = []

    def marquee(role: str, prompt: str, on_activity: Callable[[str], None] | None = None) -> str:
        prompts.append((role, prompt))
        return "Verdict: NO-GO\n\n## Summary\n\nToo big."

    attention_app.run_in_background(moved, attention, marquee).join(timeout=10)
    saved = idea(attention, item_id)
    assert prompts[0][0] == "marquee" and "Write it." in prompts[0][1]
    assert saved["run"] is None
    assert saved["thread"][-1]["role"] == "marquee"
    assert saved["thread"][-1]["verdict"] == "NO-GO"
    assert saved["stage"] == "marquee", "the author decides what happens next"


def test_a_failed_run_is_shown_and_can_be_retried(files: tuple[Path, Path]) -> None:
    attention, _ = files
    item_id = attention_app.create_idea("Briefing", "", attention)["id"]
    moved = attention_app.move(item_id, "Send to Architect", "", attention)

    def broken(role: str, prompt: str, on_activity: Callable[[str], None] | None = None) -> str:
        raise RuntimeError("Claude Code was not found.")

    attention_app.run_in_background(moved, attention, broken).join(timeout=10)
    failed = idea(attention, item_id)["run"]
    assert (failed["status"], failed["error"]) == ("failed", "Claude Code was not found.")
    retried = attention_app.move(item_id, "Retry", "", attention)
    assert retried["run"]["status"] == "running"
    assert retried["run"]["id"] != failed["id"]


def test_a_late_answer_does_not_reopen_a_dropped_idea(files: tuple[Path, Path]) -> None:
    attention, _ = files
    item_id = attention_app.create_idea("Briefing", "", attention)["id"]
    run = attention_app.move(item_id, "Send to Architect", "", attention)["run"]
    attention_app.move(item_id, "Drop", "", attention)
    attention_app.finish_run(item_id, run["id"], "A plan.", "", attention)
    saved = idea(attention, item_id)
    assert saved["stage"] == "dropped" and saved["done"]
    assert all(entry["role"] == "author" for entry in saved["thread"])


def test_runs_cut_off_by_a_stopped_server_are_marked_failed(files: tuple[Path, Path]) -> None:
    attention, _ = files
    item_id = attention_app.create_idea("Briefing", "", attention)["id"]
    attention_app.move(item_id, "Send to Architect", "", attention)
    assert attention_app.fail_stale_runs(attention) == 1
    assert idea(attention, item_id)["run"]["status"] == "failed"
    assert attention_app.fail_stale_runs(attention) == 0


def test_the_prompt_carries_the_idea_the_plan_the_review_and_the_comments() -> None:
    item = {
        "title": "Briefing",
        "body": "Write a monthly briefing.",
        "thread": [
            {"role": "author", "at": "t1", "action": "Send to Architect", "text": "use E001"},
            {"role": "architect", "at": "t2", "text": "PLAN-TEXT"},
            {"role": "author", "at": "t3", "action": "Send to Marquee", "text": ""},
            {"role": "marquee", "at": "t4", "text": "REVIEW-TEXT", "verdict": "NO-GO"},
            {"role": "author", "at": "t5", "action": "Back to Architect", "text": "fix 1"},
        ],
    }
    prompt = attention_app.build_prompt(item, "architect")
    for part in ("Write a monthly briefing.", "use E001", "PLAN-TEXT", "REVIEW-TEXT", "fix 1"):
        assert part in prompt
    assert prompt.index("PLAN-TEXT") < prompt.index("REVIEW-TEXT") < prompt.index("fix 1")
    assert "Write your plan" in prompt
    assert "first line is the verdict" in attention_app.build_prompt(item, "marquee")


@pytest.mark.parametrize(
    ("answer", "verdict"),
    [
        ("Verdict: GO\n\nFine.", "GO"),
        ("\n**Verdict: GO WITH CONDITIONS**\n", "GO WITH CONDITIONS"),
        ("Verdict: no-go", "NO-GO"),
        ("I think it is fine.\nVerdict: GO", "unclear"),
    ],
)
def test_the_verdict_is_read_from_the_first_line(answer: str, verdict: str) -> None:
    assert attention_app.verdict_of(answer) == verdict


# ---------- the roles' points and the author's answers (decision 0038) ----------

PLAN = """## Goal

A report.

```points
{"points": [
  {"id": "P1", "title": "Where it lives", "body": "Who opens it.",
   "options": [{"key": "A", "label": "A file", "detail": "simple"},
               {"key": "B", "label": "A web site"}],
   "recommended": "A"},
  {"id": "P2", "title": "Show the shares?",
   "options": [{"key": "A", "label": "Yes"}, {"key": "B", "label": "No"}],
   "recommended": "Z"},
  {"title": "no id"}
]}
```
"""

REVIEW = """Verdict: GO WITH CONDITIONS

## Summary

Mostly fine.

```points
[{"id": "O1", "title": "Stale text", "severity": "Condition", "status": "open", "fix": "Compute it."},
 {"id": "O2", "title": "Too long", "severity": "huge", "status": "???"}]
```
"""


def test_an_architects_points_are_read_from_its_block() -> None:
    text, points, problem = attention_app.parse_points(PLAN, "architect")
    assert text == "## Goal\n\nA report.", "the block leaves the text; the page shows it as cards"
    assert [point["id"] for point in points] == ["P1", "P2"]
    assert points[0]["options"][1] == {"key": "B", "label": "A web site", "detail": ""}
    assert points[0]["recommended"] == "A"
    assert "recommended" not in points[1], "a recommendation that names no option is dropped"
    assert problem == "1 point(s) could not be read and are left out."


def test_a_marquees_objections_get_a_known_severity_and_status() -> None:
    _, points, problem = attention_app.parse_points(REVIEW, "marquee")
    assert [(p["severity"], p["status"]) for p in points] == [
        ("condition", "open"),
        ("concern", "open"),
    ]
    assert points[0]["fix"] == "Compute it." and not problem


@pytest.mark.parametrize(
    ("answer", "problem"),
    [
        ("Just text.", ""),
        ("Text.\n\n```points\n{not json\n```", "could not be read"),
        ('Text.\n\n```points\n{"points": "none"}\n```', "no list"),
    ],
)
def test_an_answer_without_readable_points_keeps_all_its_text(answer: str, problem: str) -> None:
    text, points, found = attention_app.parse_points(answer, "architect")
    assert (text, points) == (answer, [])
    assert problem in found and bool(found) == bool(problem)


def answered_plan(attention: Path) -> str:
    """An idea whose plan, with two points, is waiting for the author. Returns its id."""
    item_id = str(attention_app.create_idea("Report", "", attention)["id"])
    run = attention_app.move(item_id, "Send to Architect", "", attention)["run"]
    attention_app.finish_run(item_id, run["id"], PLAN, "", attention)
    return item_id


def test_a_finished_run_keeps_its_points_and_the_verdict(files: tuple[Path, Path]) -> None:
    attention, _ = files
    item_id = answered_plan(attention)
    plan = idea(attention, item_id)["thread"][-1]
    assert [point["id"] for point in plan["points"]] == ["P1", "P2"]
    assert plan["points_problem"].startswith("1 point")
    run = attention_app.move(item_id, "Send to Marquee", "", attention)["run"]
    attention_app.finish_run(item_id, run["id"], REVIEW, "", attention)
    review = idea(attention, item_id)["thread"][-1]
    assert review["verdict"] == "GO WITH CONDITIONS"
    assert [point["id"] for point in review["points"]] == ["O1", "O2"]


def test_the_author_answers_points_one_by_one(files: tuple[Path, Path]) -> None:
    attention, _ = files
    item_id = answered_plan(attention)
    attention_app.respond(item_id, "P1", "B", " a site ", attention)
    saved = attention_app.respond(item_id, "P2", "", "Only the ranking.", attention)
    assert saved["P1"]["choice"] == "B" and saved["P1"]["text"] == "a site"
    assert saved["P2"] == {"choice": "", "text": "Only the ranking.", "at": saved["P2"]["at"]}
    assert "P2" not in attention_app.respond(item_id, "P2", "", " ", attention), "taken back"
    with pytest.raises(ValueError, match="not an option"):
        attention_app.respond(item_id, "P1", "Agree", "", attention)
    with pytest.raises(ValueError, match="no point"):
        attention_app.respond(item_id, "P9", "A", "", attention)


def test_points_cannot_be_answered_while_a_role_works(files: tuple[Path, Path]) -> None:
    attention, _ = files
    item_id = attention_app.create_idea("Report", "", attention)["id"]
    with pytest.raises(ValueError, match="no plan or review"):
        attention_app.respond(item_id, "P1", "A", "", attention)
    attention_app.move(item_id, "Send to Architect", "", attention)
    with pytest.raises(ValueError, match="no plan or review"):
        attention_app.respond(item_id, "P1", "A", "", attention)


def test_moving_on_carries_the_answers_and_lets_the_recommendation_stand(
    files: tuple[Path, Path],
) -> None:
    attention, _ = files
    item_id = answered_plan(attention)
    attention_app.respond(item_id, "P2", "B", "", attention)
    moved = attention_app.move(item_id, "Send to Marquee", "", attention)
    carried = moved["thread"][-1]["responses"]
    assert carried["P1"] == {"choice": "A", "text": "", "default": True}
    assert carried["P2"]["choice"] == "B" and "default" not in carried["P2"]
    assert "responses" not in moved, "the answers left with the move"


def test_revise_and_reply_need_a_comment_or_an_answer(files: tuple[Path, Path]) -> None:
    attention, _ = files
    item_id = answered_plan(attention)
    with pytest.raises(ValueError, match="Write a comment or answer a point"):
        attention_app.move(item_id, "Revise", "", attention)
    attention_app.respond(item_id, "P1", "B", "", attention)
    assert attention_app.move(item_id, "Revise", "", attention)["stage"] == "architect"

    item_id = attention_app.create_idea("Check", "", attention)["id"]
    run = attention_app.move(item_id, "Send to Marquee", "", attention)["run"]
    attention_app.finish_run(item_id, run["id"], REVIEW, "", attention)
    with pytest.raises(ValueError, match="Write a comment or answer a point"):
        attention_app.move(item_id, "Reply to Marquee", "", attention)
    attention_app.respond(item_id, "O1", "Disagree", "It is computed already.", attention)
    replied = attention_app.move(item_id, "Reply to Marquee", "", attention)
    assert replied["run"]["role"] == "marquee"
    assert replied["thread"][-1]["responses"]["O1"]["choice"] == "Disagree"


def test_the_marquee_is_asked_to_reason_with_the_authors_replies() -> None:
    _, plan_points, _ = attention_app.parse_points(PLAN, "architect")
    _, objections, _ = attention_app.parse_points(REVIEW, "marquee")
    item = {
        "title": "Report",
        "body": "",
        "thread": [
            {"role": "author", "at": "t1", "action": "Send to Architect", "text": ""},
            {"role": "architect", "at": "t2", "text": "PLAN", "points": plan_points},
            {
                "role": "author",
                "at": "t3",
                "action": "Send to Marquee",
                "text": "",
                "responses": {"P1": {"choice": "B", "text": "for the team"}},
            },
            {"role": "marquee", "at": "t4", "text": "REVIEW", "points": objections},
            {
                "role": "author",
                "at": "t5",
                "action": "Reply to Marquee",
                "text": "",
                "responses": {"O1": {"choice": "Disagree", "text": "it is computed"}},
            },
        ],
    }
    prompt = attention_app.build_prompt(item, "marquee")
    assert "- **P1: Where it lives** Who opens it." in prompt
    assert "  - A. A file: simple (recommended)" in prompt
    assert "- P1 → B (A web site): for the team" in prompt
    assert "- **O1** [condition, open] Stale text Fix: Compute it." in prompt
    assert "- O1 → Disagree: it is computed" in prompt
    assert "answered your review" in prompt and "first line is the verdict" in prompt


def test_each_item_is_shown_on_its_roles_page(files: tuple[Path, Path]) -> None:
    attention, decisions = files
    answered_plan(attention)
    working = attention_app.create_idea("Working", "", attention)["id"]
    attention_app.move(working, "Send to Marquee", "", attention)
    attention_app.create_idea("Mine", "", attention)
    shown = attention_app.load(attention, decisions)
    pages = {item["title"]: (item["page"], item["needs_author"]) for item in shown["items"]}
    assert pages["Report"] == ("architect", True), "a plan waits for the author"
    assert pages["Working"] == ("marquee", False), "nothing to do while the Marquee works"
    assert pages["Mine"] == ("author", True)
    assert pages["Push"] == ("builder", True), "the Builder's items are on the Builder's page"
    assert pages["0002: A title"] == ("builder", True)
    assert shown["pages"]["marquee"] == {"needs_you": 0, "working": 1}
    assert shown["pages"]["builder"]["needs_you"] == 2


def test_a_running_role_reports_its_steps(files: tuple[Path, Path]) -> None:
    attention, _ = files
    item_id = attention_app.create_idea("Report", "", attention)["id"]
    moved = attention_app.move(item_id, "Send to Architect", "", attention)
    seen: list[dict[str, Any]] = []

    def architect(role: str, prompt: str, on_activity: Callable[[str], None] | None = None) -> str:
        assert on_activity is not None
        for step in range(attention_app.ACTIVITY_KEPT + 2):
            on_activity(f"Reading file {step}")
        seen.append(dict(idea(attention, item_id)["run"]))
        return PLAN

    attention_app.run_in_background(moved, attention, architect).join(timeout=10)
    assert seen[0]["steps"] == attention_app.ACTIVITY_KEPT + 2
    assert len(seen[0]["activity"]) == attention_app.ACTIVITY_KEPT, "only the latest are kept"
    assert seen[0]["activity"][-1]["text"] == f"Reading file {attention_app.ACTIVITY_KEPT + 1}"
    attention_app.note_activity(item_id, moved["run"]["id"], "late", attention)
    assert idea(attention, item_id)["run"] is None, "a step after the answer is ignored"


# ---------- open questions (shown on the author's page) ----------

QUESTIONS = """# Open questions

Nothing here is decided.

4. **Source-of-growth method.** How to separate the two.
   A second line of the same question.
12. **The prediction model (decisions [0026](decisions/0026-x.md)).** Still open: the horizon.
"""


def test_open_questions_are_read_from_the_knowledge_repo(files: tuple[Path, Path]) -> None:
    attention, decisions = files
    (decisions.parent / "open-questions.md").write_text(QUESTIONS, encoding="utf-8")
    shown = attention_app.load(attention, decisions)
    questions = [item for item in shown["items"] if item["kind"] == "question"]
    assert [q["id"] for q in questions] == ["question-4", "question-12"]
    assert questions[0]["title"] == "4. Source-of-growth method"
    assert questions[0]["body"].endswith("A second line of the same question.")
    assert questions[1]["title"] == "12. The prediction model (decisions 0026)", (
        "links keep their text"
    )
    assert all(q["page"] == "author" and not q["needs_author"] for q in questions), (
        "an open question waits until the author is ready; it does not count as needing them"
    )


def test_the_author_can_answer_an_open_question(files: tuple[Path, Path]) -> None:
    attention, decisions = files
    (decisions.parent / "open-questions.md").write_text(QUESTIONS, encoding="utf-8")
    attention_app.save_answer("question-12", "", "One month.", attention, decisions)
    data = attention_app.read_attention(attention)
    data["answers"]["question-12"]["handled"] = True
    attention_app.write_attention(data, attention)
    shown = {item["id"]: item for item in attention_app.load(attention, decisions)["items"]}
    assert shown["question-12"]["needs_author"], "the Builder's reply needs reading"
    with pytest.raises(ValueError):
        attention_app.save_answer("question-5", "", "No such question.", attention, decisions)


# ---------- the server over HTTP ----------


@pytest.fixture
def server(files: tuple[Path, Path]) -> Iterator[tuple[str, Path]]:
    """A server on a free port, on scratch files, whose role runs answer at once.
    Yields (base URL, attention file)."""
    attention, decisions = files

    def instant(role: str, prompt: str, on_activity: Callable[[str], None] | None = None) -> str:
        return f"Verdict: GO\n\n{role} answered."

    class Handler(attention_app.Handler):
        attention_file = attention
        decisions_folder = decisions
        runner = staticmethod(instant)

    # Port 0 lets the system pick a free port.
    running = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=running.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{running.server_port}", attention
    finally:
        running.shutdown()
        running.server_close()


def post(url: str, body: dict[str, str], headers: dict[str, str] | None = None) -> Any:
    """POST JSON as the page does and return the decoded answer."""
    request = urllib.request.Request(
        url,
        json.dumps(body).encode("utf-8"),
        {"Content-Type": "application/json", **(headers or {})},
        method="POST",
    )
    with OPENER.open(request) as response:
        return json.load(response)


def test_the_server_shows_the_items_and_takes_answers(server: tuple[str, Path]) -> None:
    base, attention = server
    with OPENER.open(base + "/") as response:
        assert b"Following the money" in response.read()
    for path in ("/architect", "/marquee", "/builder", "/attention.js", "/common.css"):
        with OPENER.open(base + path) as response:
            assert response.status == 200, path

    with OPENER.open(base + "/api/items") as response:
        shown = json.load(response)
    assert [item["id"] for item in shown["items"]] == ["decision-0002", "push"]
    assert shown["moves"] == attention_app.MOVES, "the page offers the moves the server accepts"

    assert (
        post(base + "/api/answer", {"id": "push", "choice": "Now", "text": ""})["choice"] == "Now"
    )
    assert attention_app.read_attention(attention)["answers"]["push"]["choice"] == "Now"

    with pytest.raises(urllib.error.HTTPError) as refused:
        post(base + "/api/answer", {"id": "no-such-item", "choice": "Now"})
    assert refused.value.code == 400


def test_the_server_takes_an_idea_and_runs_the_role(server: tuple[str, Path]) -> None:
    base, attention = server
    new = post(base + "/api/idea", {"title": "Briefing", "body": "Write it."})
    moved = post(base + "/api/move", {"id": new["id"], "action": "Send to Marquee", "comment": ""})
    assert moved["run"]["status"] == "running"
    for _ in range(100):  # the stand-in answers at once; give its thread up to 5 seconds
        if idea(attention, new["id"])["run"] is None:
            break
        threading.Event().wait(0.05)
    assert idea(attention, new["id"])["thread"][-1]["text"] == "Verdict: GO\n\nmarquee answered."
    with pytest.raises(urllib.error.HTTPError) as no_point:
        post(base + "/api/respond", {"id": new["id"], "point": "O1", "choice": "Agree"})
    assert no_point.value.code == 400, "the stand-in's review has no objections"


def test_requests_not_from_the_page_are_refused(server: tuple[str, Path]) -> None:
    base, _ = server
    body = {"title": "From elsewhere", "body": ""}

    form = urllib.request.Request(base + "/api/idea", b"title=x", method="POST")
    with pytest.raises(urllib.error.HTTPError) as not_json:
        OPENER.open(form)
    assert not_json.value.code == 415, "a plain form, which any web site can send, is refused"

    with pytest.raises(urllib.error.HTTPError) as other_site:
        post(base + "/api/idea", body, {"Origin": "http://evil.example"})
    assert other_site.value.code == 403

    with pytest.raises(urllib.error.HTTPError) as other_host:
        post(base + "/api/idea", body, {"Host": "evil.example"})
    assert other_host.value.code == 403, "a name pointed at 127.0.0.1 is refused"

    port = base.rsplit(":", 1)[1]
    same = post(base + "/api/idea", body, {"Origin": f"http://127.0.0.1:{port}"})
    assert same["title"] == "From elsewhere", "the page's own origin is accepted"


# ---------- the author's real file ----------


def test_the_real_attention_file_is_well_formed() -> None:
    real = PROJECT / "author" / "attention.json"
    if not real.exists():
        pytest.skip("author/ is not committed, so it is missing on a fresh copy")
    data = attention_app.read_attention(real)
    ids = [item["id"] for item in data["items"]]
    assert len(ids) == len(set(ids)), "two items share an id"
    for item in data["items"]:
        kind = item["kind"]
        assert kind in attention_app.KINDS, f"{item['id']}: unknown kind"
        assert kind not in attention_app.FROM_KNOWLEDGE, f"{item['id']}: read from knowledge/"
        assert item["title"], f"{item['id']}: no title"
        assert isinstance(item.get("options", []), list), f"{item['id']}: options must be a list"
        if item["kind"] == "idea":
            assert item["stage"] in attention_app.STAGES, f"{item['id']}: unknown stage"
            assert isinstance(item["thread"], list), f"{item['id']}: thread must be a list"
    for item_id in data["answers"]:
        # An answered decision leaves the page once its record is accepted or rejected,
        # so a decision id only has to name a record that exists. A settled open question
        # leaves its file, and its number is never reused, so any question number will do.
        record = list(attention_app.DECISIONS.glob(item_id.removeprefix("decision-") + "-*.md"))
        question = item_id.startswith("question-") and item_id[9:].isdigit()
        assert item_id in ids or (item_id.startswith("decision-") and record) or question, item_id
