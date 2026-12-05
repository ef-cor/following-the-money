"""Tests for tools/pedagogue.py, the Pedagogue's knowledge base and its page (decision 0036).

Every test uses a scratch database. No test starts Claude Code: the Pedagogue is
replaced by a stand-in that answers at once.
"""

import json
import threading
import urllib.error
import urllib.request
from collections.abc import Iterator
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Any

import attention_app
import pedagogue
import pytest

OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

ANSWER = """Ridge regression shrinks the coefficients.

## Check yourself

1. What does alpha do?

=== NOTE: ridge-regression | Ridge regression ===
A linear regression with a penalty on large coefficients."""


def test_the_note_is_split_from_the_answer() -> None:
    answer, note = pedagogue.split_note(ANSWER)
    assert answer.startswith("Ridge regression shrinks") and answer.endswith("alpha do?")
    assert note == (
        "ridge-regression",
        "Ridge regression",
        "A linear regression with a penalty on large coefficients.",
    )
    assert pedagogue.split_note("Just an answer.") == ("Just an answer.", None)
    # A slug the agent file does not allow (spaces, capitals) is not taken for a note line.
    assert pedagogue.split_note("A.\n=== NOTE: Ridge Regression | R ===\nx")[1] is None


def test_an_answer_and_its_note_are_stored_and_found(tmp_path: Path) -> None:
    db = tmp_path / "pedagogue.db"
    question_id = pedagogue.add_question("  What is ridge regression?  ", db)
    assert pedagogue.overview(db)["questions"][0]["status"] == "thinking"

    pedagogue.save_answer(question_id, ANSWER, db)
    stored = pedagogue.overview(db)
    question = stored["questions"][0]
    assert (question["question"], question["status"], question["note_slug"]) == (
        "What is ridge regression?",
        "answered",
        "ridge-regression",
    )
    assert "=== NOTE" not in question["answer"]
    assert [note["slug"] for note in stored["notes"]] == ["ridge-regression"]

    hits = pedagogue.search("penalty coefficients", db)
    assert [(hit["kind"], hit["ref"]) for hit in hits] == [("note", "ridge-regression")]
    assert "[penalty]" in hits[0]["snippet"]


def test_a_later_answer_revises_the_note_instead_of_adding_one(tmp_path: Path) -> None:
    db = tmp_path / "pedagogue.db"
    pedagogue.save_answer(pedagogue.add_question("What is ridge?", db), ANSWER, db)
    revised = (
        "Shorter.\n=== NOTE: ridge-regression | Ridge regression ===\nNow with alpha explained."
    )
    pedagogue.save_answer(pedagogue.add_question("And alpha?", db), revised, db)
    notes = pedagogue.overview(db)["notes"]
    assert len(notes) == 1 and notes[0]["body"] == "Now with alpha explained."
    assert pedagogue.search("penalty", db) == [], "the old note text is no longer searchable"
    assert {hit["kind"] for hit in pedagogue.search("alpha explained", db)} == {"note"}


def test_related_entries_go_into_the_prompt(tmp_path: Path) -> None:
    db = tmp_path / "pedagogue.db"
    pedagogue.save_answer(pedagogue.add_question("What is ridge regression?", db), ANSWER, db)
    context = pedagogue.related("How does the ridge penalty work?", db)
    assert context and context[0]["ref"] == "ridge-regression"
    prompt = pedagogue.build_prompt("How does the ridge penalty work?", context)
    assert "How does the ridge penalty work?" in prompt
    assert "Note: Ridge regression (slug: ridge-regression)" in prompt
    assert pedagogue.related("what is the", db) == [], "stop words alone match nothing"


def test_search_text_cannot_break_the_query(tmp_path: Path) -> None:
    db = tmp_path / "pedagogue.db"
    pedagogue.save_answer(pedagogue.add_question("What is ridge?", db), ANSWER, db)
    # Quotes, brackets and FTS5 operators are reduced to plain quoted words, so this
    # searches for "penalty" and "near" instead of raising a syntax error.
    assert pedagogue.search('penalty" OR (NEAR', db) == []
    assert pedagogue.search('(penalty"', db)[0]["ref"] == "ridge-regression"
    assert pedagogue.match_query('a "b" c*', every_word=True) == ""


def test_asking_runs_the_pedagogue_in_the_background(tmp_path: Path) -> None:
    db = tmp_path / "pedagogue.db"
    received: list[tuple[str, str]] = []

    def stand_in(role: str, prompt: str) -> str:
        received.append((role, prompt))
        return ANSWER

    question_id = pedagogue.ask("What is ridge regression?", db, stand_in)
    for thread in threading.enumerate():
        if thread is not threading.current_thread() and thread.daemon:
            thread.join(timeout=10)
    assert received[0][0] == "pedagogue"
    assert pedagogue.overview(db)["questions"][0]["id"] == question_id
    assert pedagogue.overview(db)["questions"][0]["status"] == "answered"
    with pytest.raises(ValueError):
        pedagogue.ask("   ", db, stand_in)


def test_a_failed_question_shows_why_and_can_be_asked_again(tmp_path: Path) -> None:
    db = tmp_path / "pedagogue.db"

    def broken(role: str, prompt: str) -> str:
        raise RuntimeError("No answer after 15 minutes.")

    question_id = pedagogue.add_question("What is ridge?", db)
    pedagogue.answer_in_background(question_id, "prompt", db, broken).join(timeout=10)
    failed = pedagogue.overview(db)["questions"][0]
    assert (failed["status"], failed["error"]) == ("failed", "No answer after 15 minutes.")

    done = threading.Event()

    def working(role: str, prompt: str) -> str:
        done.set()
        return ANSWER

    pedagogue.retry(question_id, db, working)
    assert done.wait(timeout=10)
    for _ in range(100):
        if pedagogue.overview(db)["questions"][0]["status"] == "answered":
            break
        threading.Event().wait(0.05)
    assert pedagogue.overview(db)["questions"][0]["status"] == "answered"
    with pytest.raises(ValueError):
        pedagogue.retry(question_id, db, working)


def test_questions_cut_off_by_a_stopped_server_are_marked_failed(tmp_path: Path) -> None:
    db = tmp_path / "pedagogue.db"
    assert pedagogue.fail_stale(db) == 0, "no database yet, nothing to do"
    pedagogue.add_question("What is ridge?", db)
    assert pedagogue.fail_stale(db) == 1
    assert pedagogue.overview(db)["questions"][0]["status"] == "failed"


@pytest.fixture
def server(tmp_path: Path) -> Iterator[tuple[str, Path]]:
    """The attention page's server with the Pedagogue's routes on a scratch database.
    Yields (base URL, database)."""
    db = tmp_path / "pedagogue.db"

    class Handler(attention_app.Handler):
        attention_file = tmp_path / "attention.json"

    pedagogue.install(Handler, db, lambda role, prompt: ANSWER)
    running = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=running.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{running.server_port}", db
    finally:
        running.shutdown()
        running.server_close()


def post(url: str, body: dict[str, Any]) -> Any:
    request = urllib.request.Request(
        url, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"}, method="POST"
    )
    with OPENER.open(request) as response:
        return json.load(response)


def get(url: str) -> Any:
    with OPENER.open(url) as response:
        return json.load(response)


def test_the_learn_page_asks_and_finds(server: tuple[str, Path]) -> None:
    base, _ = server
    with OPENER.open(base + "/learn") as response:
        assert b"Ask the Pedagogue" in response.read()
    with OPENER.open(base + "/common.js") as response:
        assert b"function markdown" in response.read()

    asked = post(base + "/api/learn/ask", {"question": "What is ridge regression?"})
    for _ in range(100):
        if get(base + "/api/learn")["questions"][0]["status"] == "answered":
            break
        threading.Event().wait(0.05)
    shown = get(base + "/api/learn")
    assert shown["questions"][0]["id"] == asked["id"]
    assert shown["questions"][0]["status"] == "answered"
    assert get(base + "/api/learn/search?q=penalty")[0]["ref"] == "ridge-regression"

    with pytest.raises(urllib.error.HTTPError) as refused:
        post(base + "/api/learn/retry", {"id": "one"})
    assert refused.value.code == 400


def test_installing_the_routes_leaves_the_base_class_alone(server: tuple[str, Path]) -> None:
    assert "/learn" not in attention_app.Handler.extra_get
    assert "/api/learn/ask" not in attention_app.Handler.extra_post
