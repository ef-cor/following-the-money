"""Tests for the attention page's server, tools/attention_app.py (decision 0029).

Every test works on scratch files, except the last, which checks the author's
real author/attention.json when it exists.
"""

import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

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


def test_the_server_shows_the_items_and_takes_answers(files: tuple[Path, Path]) -> None:
    attention, decisions = files

    class Handler(attention_app.Handler):
        attention_file = attention
        decisions_folder = decisions

    # Port 0 lets the system pick a free port.
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with OPENER.open(base + "/") as response:
            assert b"Attention list" in response.read()

        with OPENER.open(base + "/api/items") as response:
            items = json.load(response)["items"]
        assert [item["id"] for item in items] == ["decision-0002", "push"]

        answer = json.dumps({"id": "push", "choice": "Now", "text": ""}).encode("utf-8")
        with OPENER.open(urllib.request.Request(base + "/api/answer", answer, method="POST")) as r:
            assert json.load(r)["choice"] == "Now"
        assert attention_app.read_attention(attention)["answers"]["push"]["choice"] == "Now"

        bad = json.dumps({"id": "no-such-item", "choice": "Now"}).encode("utf-8")
        with pytest.raises(urllib.error.HTTPError) as refused:
            OPENER.open(urllib.request.Request(base + "/api/answer", bad, method="POST"))
        assert refused.value.code == 400
    finally:
        server.shutdown()
        server.server_close()


def test_the_real_attention_file_is_well_formed() -> None:
    real = PROJECT / "author" / "attention.json"
    if not real.exists():
        pytest.skip("author/ is not committed, so it is missing on a fresh copy")
    data = attention_app.read_attention(real)
    ids = [item["id"] for item in data["items"]]
    assert len(ids) == len(set(ids)), "two items share an id"
    for item in data["items"]:
        assert item["kind"] in attention_app.KINDS[1:], f"{item['id']}: unknown kind"
        assert item["title"], f"{item['id']}: no title"
        assert isinstance(item.get("options", []), list), f"{item['id']}: options must be a list"
    for item_id in data["answers"]:
        # An answered decision leaves the page once its record is accepted or rejected,
        # so a decision id only has to name a record that exists.
        record = list(attention_app.DECISIONS.glob(item_id.removeprefix("decision-") + "-*.md"))
        assert item_id in ids or (item_id.startswith("decision-") and record), item_id
