"""A local web page for everything that needs the author (decision 0029).

Start it with `uv run python tools/attention_app.py`. It opens
http://127.0.0.1:8765 in the browser; stop it with Ctrl+C. A different port can
be given as the first argument.

The page lists two kinds of item:

- Decisions waiting for the author: every record in knowledge/decisions/ whose
  status is `proposed`. They are read from the records on every request, so a
  new proposal appears and an accepted one disappears without anyone keeping a
  list in step.
- Items the agent writes to author/attention.json: things the author has to do,
  older records a newer decision made out of date, and what was not verified.

For each item the author can pick an option and write a comment. The answer is
saved in author/attention.json under "answers", keyed by the item's id. The agent
acts on it, sets the answer's "handled" to true, may add a "reply" that the page
shows, and sets the item's "done" to true. The hook .claude/hooks/new_answers.py
passes answers the agent has not handled yet to the agent.

The server accepts connections from this computer only (127.0.0.1), and the only
file it writes is author/attention.json.
"""

import json
import os
import re
import sys
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DECISIONS = ROOT / "knowledge" / "decisions"
ATTENTION = ROOT / "author" / "attention.json"
PAGE = Path(__file__).resolve().parent / "attention_page.html"

# An uncommon port, so the page rarely clashes with another local server.
PORT = 8765

# The kinds of item, in the order the page shows them. "decision" items come from
# the records; the agent writes the other four kinds to author/attention.json.
KINDS = ("decision", "action", "later", "older-record", "not-verified")

# The options offered for every proposed decision.
DECISION_OPTIONS = ["Accept", "Accept with changes", "Reject"]

# A record's front matter: the block between the first two "---" lines (decision 0031).
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)

# A record is waiting for the author when its front matter has exactly this line.
PROPOSED = re.compile(r"^status: proposed$", re.MULTILINE)


def read_attention(attention_file: Path) -> dict[str, Any]:
    """Return the agent's items and the author's answers; both empty if there is no file."""
    if not attention_file.exists():
        return {"items": [], "answers": {}}
    data: dict[str, Any] = json.loads(attention_file.read_text(encoding="utf-8"))
    data.setdefault("items", [])
    data.setdefault("answers", {})
    return data


def write_attention(data: dict[str, Any], attention_file: Path) -> None:
    """Save the file in one step, so nobody ever reads it half written.

    The text goes to a temporary file first, which then replaces the real one.
    """
    attention_file.parent.mkdir(parents=True, exist_ok=True)
    temporary = attention_file.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temporary, attention_file)


def proposed_decisions(decisions_folder: Path) -> list[dict[str, Any]]:
    """Return one item for each decision record whose status is `proposed`.

    The item's body is the record without its front matter, so the page shows the
    record in full from its title down. A file without front matter is skipped.
    """
    items = []
    for record in sorted(decisions_folder.glob("[0-9][0-9][0-9][0-9]-*.md")):
        text = record.read_text(encoding="utf-8")
        front = FRONT_MATTER.match(text)
        if not front or not PROPOSED.search(front.group(1)):
            continue
        body = text[front.end() :]
        items.append(
            {
                "id": f"decision-{record.name[:4]}",
                "kind": "decision",
                "title": body.splitlines()[0].removeprefix("# "),
                "body": body,
                "options": DECISION_OPTIONS,
                "done": False,
            }
        )
    return items


def load(attention_file: Path, decisions_folder: Path) -> dict[str, Any]:
    """Return everything the page shows: proposed decisions first, then the agent's items."""
    data = read_attention(attention_file)
    return {
        "items": proposed_decisions(decisions_folder) + data["items"],
        "answers": data["answers"],
    }


def save_answer(
    item_id: str, choice: str, text: str, attention_file: Path, decisions_folder: Path
) -> dict[str, Any]:
    """Store the author's answer to one item, replacing any earlier answer to it.

    Raises ValueError for an item that is not on the page, or an answer with
    neither an option nor a comment.
    """
    if not choice and not text.strip():
        raise ValueError("Pick an option or write a comment.")
    shown = {item["id"] for item in load(attention_file, decisions_folder)["items"]}
    if item_id not in shown:
        raise ValueError(f"There is no item {item_id!r} on the page.")
    answer = {
        "choice": choice,
        "text": text.strip(),
        "at": datetime.now().isoformat(timespec="seconds"),
        "handled": False,
    }
    data = read_attention(attention_file)
    data["answers"][item_id] = answer
    write_attention(data, attention_file)
    return answer


class Handler(BaseHTTPRequestHandler):
    """Answers the page's three requests.

    GET /            the page itself
    GET /api/items   the items and answers, as JSON
    POST /api/answer one answer: {"id": ..., "choice": ..., "text": ...}

    The two paths are class attributes so that tests can point them at scratch files.
    """

    attention_file = ATTENTION
    decisions_folder = DECISIONS

    def do_GET(self) -> None:
        if self.path == "/":
            self.send(200, "text/html; charset=utf-8", PAGE.read_bytes())
        elif self.path == "/api/items":
            self.send_json(200, load(self.attention_file, self.decisions_folder))
        else:
            self.send_json(404, {"error": "Not found."})

    def do_POST(self) -> None:
        if self.path != "/api/answer":
            self.send_json(404, {"error": "Not found."})
            return
        length = int(self.headers.get("Content-Length", "0"))
        try:
            request = json.loads(self.rfile.read(length))
            answer = save_answer(
                str(request.get("id", "")),
                str(request.get("choice", "")),
                str(request.get("text", "")),
                self.attention_file,
                self.decisions_folder,
            )
        # ValueError covers broken JSON and refused answers; AttributeError a body
        # that is JSON but not an object, such as a list.
        except (ValueError, AttributeError) as error:
            self.send_json(400, {"error": str(error)})
            return
        self.send_json(200, answer)

    def send_json(self, status: int, data: object) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send(status, "application/json; charset=utf-8", body)

    def send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        # Always fetch fresh data: the agent may have changed the file since.
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: Any) -> None:
        """Print nothing. By default every request is logged, and the page asks every few seconds."""


def main() -> None:
    """Start the server, open the page in the browser, and run until Ctrl+C."""
    port = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}"
    print(f"Attention list: {url}  (Ctrl+C to stop)")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
