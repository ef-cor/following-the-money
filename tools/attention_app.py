"""A local web page for everything that needs the author (decisions 0029 and 0036).

Start it with `uv run python tools/attention_app.py`. It opens
http://127.0.0.1:8765 in the browser; stop it with Ctrl+C. A different port can
be given as the first argument. The same server shows the Pedagogue's page at
/learn (tools/pedagogue.py).

The page lists three kinds of item:

- Ideas, which move through the four roles of decision 0036. The author writes
  an idea on the page (or the Builder, the main Claude Code session, proposes
  one), and every move is the author's: send it to the Architect for a plan,
  to the Marquee for critique, give the go-ahead, or drop it. When an idea
  reaches the Architect's or the Marquee's stage, the server runs that role in
  the background (tools/roles.py, decision 0037) and adds its answer to the
  idea's thread. An idea with the go-ahead waits at "build" until the Builder
  picks it up; the hook .claude/hooks/new_answers.py tells the Builder.
- Decisions waiting for the author: every record in knowledge/decisions/ whose
  status is `proposed`. They are read from the records on every request.
- The Builder's other items in author/attention.json: things the author has to
  do, older records a newer decision made out of date, and what was not verified.
  For these the author picks an option and writes a comment; the answer is saved
  under "answers" and the hook passes it to the Builder, who replies.

The server accepts connections from this computer only (127.0.0.1), answers
only requests addressed to 127.0.0.1 or localhost, and refuses POST requests
that are not JSON or that come from another web site. The only files it writes
are author/attention.json and the Pedagogue's author/pedagogue.db.
"""

import json
import os
import re
import sys
import threading
import webbrowser
from collections.abc import Callable
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, ClassVar

import pedagogue
import roles

ROOT = Path(__file__).resolve().parent.parent
DECISIONS = ROOT / "knowledge" / "decisions"
ATTENTION = ROOT / "author" / "attention.json"
PAGE = Path(__file__).resolve().parent / "attention_page.html"
# Script helpers shared by this page and the Pedagogue's page, served at /common.js.
COMMON_SCRIPT = Path(__file__).resolve().parent / "page_common.js"

# An uncommon port, so the page rarely clashes with another local server.
PORT = 8765

# The kinds of item, in the order the page shows them. "decision" items come from
# the records; the other kinds are kept in author/attention.json.
KINDS = ("decision", "idea", "action", "later", "older-record", "not-verified")

# The options offered for every proposed decision.
DECISION_OPTIONS = ["Accept", "Accept with changes", "Reject"]

# The stages an idea passes through (decision 0036). "build" waits for the Builder.
STAGES = ("author", "architect", "marquee", "build", "done", "dropped")

# The author's moves: for each stage, the button the author presses and the stage
# it leads to. Every move is the author's. The Architect's stage is entered only
# from the author's own moves, and its only way forward is the Marquee: no move
# leads from "architect" to "build".
MOVES: dict[str, dict[str, str]] = {
    "author": {
        "Send to Architect": "architect",
        "Send to Marquee": "marquee",
        "Go ahead": "build",
        "Drop": "dropped",
    },
    "architect": {"Send to Marquee": "marquee", "Revise": "architect", "Drop": "dropped"},
    "marquee": {
        "Go ahead": "build",
        "Back to Architect": "architect",
        "Ask Marquee again": "marquee",
        "Back to me": "author",
        "Drop": "dropped",
    },
    "build": {},
    "done": {},
    "dropped": {},
}

# Moves that ask a role to do its work again, which only makes sense with a
# comment saying what to change.
NEEDS_COMMENT = {"Revise", "Ask Marquee again"}

# Runs the role of the current stage again after its run failed.
RETRY = "Retry"

# The role that works at a stage. The other stages wait for the author or the Builder.
ROLE_AT = {"architect": "architect", "marquee": "marquee"}

# Stages after which nothing more happens to an idea.
FINISHED = ("done", "dropped")

# The Marquee's verdicts. The first line of its answer names one (.claude/agents/marquee.md).
VERDICT = re.compile(r"^\W*Verdict:\W*(GO WITH CONDITIONS|NO-GO|GO)\b", re.IGNORECASE)

# Each role's name as the prompt and the page write it.
ROLE_NAMES = {
    "author": "The author",
    "architect": "The Architect",
    "marquee": "The Marquee",
    "builder": "The Builder",
}

# A record's front matter: the block between the first two "---" lines (decision 0031).
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)

# A record is waiting for the author when its front matter has exactly this line.
PROPOSED = re.compile(r"^status: proposed$", re.MULTILINE)

# Every read-modify-write of the attention file happens under this lock. The
# page's requests and the background role runs are threads of the same server,
# and two of them saving at once would lose one change.
LOCK = threading.Lock()

# Something that runs a role on a prompt and returns its answer: roles.run_role,
# or a stand-in in the tests.
Runner = Callable[[str, str], str]


def now() -> str:
    """The current time as the attention file writes it, to the second."""
    return datetime.now().isoformat(timespec="seconds")


def read_attention(attention_file: Path) -> dict[str, Any]:
    """Return the items and the author's answers; both empty if there is no file."""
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
    """Return everything the page shows.

    Proposed decisions first, then the attention file's items, the answers, and
    the moves, so that the page offers exactly the buttons the server accepts.
    """
    data = read_attention(attention_file)
    return {
        "items": proposed_decisions(decisions_folder) + data["items"],
        "answers": data["answers"],
        "moves": MOVES,
        "needs_comment": sorted(NEEDS_COMMENT),
    }


def save_answer(
    item_id: str, choice: str, text: str, attention_file: Path, decisions_folder: Path
) -> dict[str, Any]:
    """Store the author's answer to one item, replacing any earlier answer to it.

    Ideas are not answered this way; they move with move(). Raises ValueError
    for an item that is not on the page, an idea, or an answer with neither an
    option nor a comment.
    """
    if not choice and not text.strip():
        raise ValueError("Pick an option or write a comment.")
    shown = {
        item["id"]
        for item in load(attention_file, decisions_folder)["items"]
        if item["kind"] != "idea"
    }
    if item_id not in shown:
        raise ValueError(f"There is no item {item_id!r} to answer on the page.")
    answer = {"choice": choice, "text": text.strip(), "at": now(), "handled": False}
    with LOCK:
        data = read_attention(attention_file)
        data["answers"][item_id] = answer
        write_attention(data, attention_file)
    return answer


def find_idea(data: dict[str, Any], item_id: str) -> dict[str, Any]:
    """Return the idea with this id from the attention file's data. Raises ValueError if absent."""
    for item in data["items"]:
        if item["id"] == item_id and item.get("kind") == "idea":
            found: dict[str, Any] = item
            return found
    raise ValueError(f"There is no idea {item_id!r} on the page.")


def create_idea(
    title: str, body: str, attention_file: Path, origin: str = "author"
) -> dict[str, Any]:
    """Add a new idea at the author's stage and return it.

    `origin` says who wrote it: "author" from the page, "builder" for a proposal
    by the Builder. Either way, the author decides what happens to it.
    The id is "idea-" and the time, made unique if two ideas arrive in the same
    second. Raises ValueError for an idea without a title.
    """
    if not title.strip():
        raise ValueError("Give the idea a title.")
    with LOCK:
        data = read_attention(attention_file)
        taken = {item["id"] for item in data["items"]}
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        item_id, number = f"idea-{stamp}", 2
        while item_id in taken:
            item_id, number = f"idea-{stamp}-{number}", number + 1
        item: dict[str, Any] = {
            "id": item_id,
            "kind": "idea",
            "title": title.strip(),
            "body": body.strip(),
            "from": origin,
            "stage": "author",
            "thread": [],
            "run": None,
            "done": False,
        }
        data["items"].append(item)
        write_attention(data, attention_file)
    return item


def move(item_id: str, action: str, comment: str, attention_file: Path) -> dict[str, Any]:
    """Apply one of the author's moves to an idea and return the idea as it is now.

    The move and the comment are added to the idea's thread. If the new stage
    has a role, the idea gets a run marked "running"; the caller starts it with
    run_in_background. Raises ValueError for a move the idea's stage does not
    offer, a move that needs a comment and has none, Retry without a failed run,
    and any move but Drop while a role is still working.
    """
    with LOCK:
        data = read_attention(attention_file)
        item = find_idea(data, item_id)
        stage, run = item["stage"], item.get("run")
        if run and run["status"] == "running" and action != "Drop":
            raise ValueError(f"{ROLE_NAMES[run['role']]} is still working on it.")
        if action == RETRY:
            if not run or run["status"] != "failed":
                raise ValueError("There is no failed run to retry.")
            new_stage = stage
        elif action in MOVES[stage]:
            if action in NEEDS_COMMENT and not comment.strip():
                raise ValueError("Write a comment saying what to change.")
            new_stage = MOVES[stage][action]
        else:
            raise ValueError(f"{action!r} is not possible at the {stage} stage.")
        entry = {"role": "author", "at": now(), "action": action, "text": comment.strip()}
        item["thread"].append(entry)
        item["stage"] = new_stage
        item["done"] = new_stage in FINISHED
        role = ROLE_AT.get(new_stage)
        # The run's id names the thread entry that started it, so a late answer
        # from an earlier run can be recognised and ignored.
        run_id = f"{item_id}-{len(item['thread'])}"
        item["run"] = (
            {"id": run_id, "role": role, "status": "running", "started": now()} if role else None
        )
        if new_stage == "build":
            item["picked_up"] = False
        write_attention(data, attention_file)
    return item


def build_prompt(item: dict[str, Any], role: str) -> str:
    """The text a role receives: the idea, everything said about it so far, and its task.

    The Marquee sees the Architect's plans but nothing of how the Architect
    arrived at them: a run's answer is its only output.
    """
    parts = [
        f"{ROLE_NAMES[role]}: below is an idea from the author's attention page (decision 0036).",
        f"# The author's idea: {item['title']}",
        item["body"] or "(no description beyond the title)",
    ]
    if item["thread"]:
        parts.append("# What has happened so far, oldest first")
    for entry in item["thread"]:
        if entry["role"] == "author":
            heading = f"## The author, {entry['at']}: {entry['action']}"
            parts.append(heading + ("\n\n" + entry["text"] if entry["text"] else ""))
        else:
            parts.append(f"## {ROLE_NAMES[entry['role']]}, {entry['at']}\n\n{entry['text']}")
    if role == "architect":
        task = (
            "Write your plan for this idea, as your instructions describe. If you wrote a plan "
            "before, answer every comment and objection that came after it."
        )
    else:
        task = (
            "Review the Architect's latest plan above, or the idea itself if there is no plan, "
            "as your instructions describe. Your first line is the verdict."
        )
    parts.append("# Your task\n\n" + task)
    return "\n\n".join(parts)


def verdict_of(answer: str) -> str:
    """The Marquee's verdict from the first line of its answer, or "unclear" if it gave none."""
    first = next((line for line in answer.splitlines() if line.strip()), "")
    match = VERDICT.match(first)
    return match.group(1).upper() if match else "unclear"


def finish_run(item_id: str, run_id: str, answer: str, error: str, attention_file: Path) -> None:
    """Record how a role run ended: its answer in the thread, or the error on the run.

    Ignored if the idea has moved on since the run started (it was dropped, or
    it is a different run now), so a late answer never reopens an idea.
    """
    with LOCK:
        data = read_attention(attention_file)
        try:
            item = find_idea(data, item_id)
        except ValueError:
            return
        run = item.get("run")
        if not run or run["id"] != run_id:
            return
        if error:
            run.update(status="failed", error=error, ended=now())
        else:
            entry = {"role": run["role"], "at": now(), "text": answer}
            if run["role"] == "marquee":
                entry["verdict"] = verdict_of(answer)
            item["thread"].append(entry)
            item["run"] = None
        write_attention(data, attention_file)


def run_in_background(
    item: dict[str, Any], attention_file: Path, runner: Runner = roles.run_role
) -> threading.Thread:
    """Start the idea's running role in a thread and return the thread.

    The thread is a daemon: if the server stops, the run is abandoned, and
    fail_stale_runs marks it failed when the server starts again.
    """
    run = item["run"]
    prompt = build_prompt(item, run["role"])

    def work() -> None:
        try:
            answer = runner(run["role"], prompt)
        # Any failure must reach the page; otherwise the idea would show "working" forever.
        except Exception as failure:  # noqa: BLE001
            finish_run(
                item["id"], run["id"], "", str(failure) or type(failure).__name__, attention_file
            )
        else:
            finish_run(item["id"], run["id"], answer, "", attention_file)

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    return thread


def fail_stale_runs(attention_file: Path) -> int:
    """Mark every run still "running" as failed, and return how many there were.

    Called when the server starts: a run that was going when the server last
    stopped can no longer report back.
    """
    stale = 0
    with LOCK:
        data = read_attention(attention_file)
        for item in data["items"]:
            run = item.get("run")
            if item.get("kind") == "idea" and run and run["status"] == "running":
                run.update(
                    status="failed",
                    error="The page's server stopped while this was running. Press Retry.",
                    ended=now(),
                )
                stale += 1
        if stale:
            write_attention(data, attention_file)
    return stale


class Handler(BaseHTTPRequestHandler):
    """Answers the page's requests.

    GET  /            the page itself
    GET  /common.js   the script helpers both pages use
    GET  /api/items   the items, answers and moves, as JSON
    POST /api/answer  an answer to a non-idea item: {"id", "choice", "text"}
    POST /api/idea    a new idea: {"title", "body"}
    POST /api/move    one of the author's moves: {"id", "action", "comment"}

    Requests under /learn and /api/learn go to the Pedagogue's routes, added by
    tools/pedagogue.py (`extra_get` and `extra_post`).

    The paths and the runner are class attributes so that tests can point them
    at scratch files and a stand-in for Claude Code.
    """

    attention_file = ATTENTION
    decisions_folder = DECISIONS
    runner: Runner = staticmethod(roles.run_role)
    # Further routes: path -> function(handler, query) for GET, (handler, request) for POST.
    extra_get: ClassVar[dict[str, Callable[["Handler", str], None]]] = {}
    extra_post: ClassVar[dict[str, Callable[["Handler", dict[str, Any]], None]]] = {}

    def do_GET(self) -> None:
        if not self.addressed_to_this_computer():
            return
        path, _, query = self.path.partition("?")
        if path == "/":
            self.send(200, "text/html; charset=utf-8", PAGE.read_bytes())
        elif path == "/common.js":
            self.send(200, "text/javascript; charset=utf-8", COMMON_SCRIPT.read_bytes())
        elif path == "/api/items":
            self.send_json(200, load(self.attention_file, self.decisions_folder))
        elif path in self.extra_get:
            self.extra_get[path](self, query)
        else:
            self.send_json(404, {"error": "Not found."})

    def do_POST(self) -> None:
        if not self.addressed_to_this_computer() or not self.sent_by_the_page():
            return
        length = int(self.headers.get("Content-Length", "0"))
        try:
            request = json.loads(self.rfile.read(length))
            if not isinstance(request, dict):
                raise TypeError("The request must be a JSON object.")
            if self.path == "/api/answer":
                result: Any = save_answer(
                    str(request.get("id", "")),
                    str(request.get("choice", "")),
                    str(request.get("text", "")),
                    self.attention_file,
                    self.decisions_folder,
                )
            elif self.path == "/api/idea":
                result = create_idea(
                    str(request.get("title", "")), str(request.get("body", "")), self.attention_file
                )
            elif self.path == "/api/move":
                result = move(
                    str(request.get("id", "")),
                    str(request.get("action", "")),
                    str(request.get("comment", "")),
                    self.attention_file,
                )
                if result["run"]:
                    run_in_background(result, self.attention_file, self.runner)
            elif self.path in self.extra_post:
                self.extra_post[self.path](self, request)
                return
            else:
                self.send_json(404, {"error": "Not found."})
                return
        # ValueError covers broken JSON and refused requests; TypeError JSON that is not an object.
        except (ValueError, TypeError) as error:
            self.send_json(400, {"error": str(error)})
            return
        self.send_json(200, result)

    def addressed_to_this_computer(self) -> bool:
        """Refuse a request whose Host is not 127.0.0.1 or localhost on this port.

        A web site could otherwise point its own name at 127.0.0.1 (DNS rebinding)
        and read or change the page through the browser.
        """
        address = self.server.server_address
        port = address[1] if isinstance(address, tuple) else None
        if self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}"):
            return True
        self.send_json(403, {"error": "Only requests to 127.0.0.1 or localhost are answered."})
        return False

    def sent_by_the_page(self) -> bool:
        """Refuse a POST that is not JSON or that comes from another web site.

        A browser lets any web site send a plain form to 127.0.0.1. It sends JSON
        only after asking this server, which never says yes, and it names the
        sending site in the Origin header.
        """
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "Send JSON."})
            return False
        origin = self.headers.get("Origin")
        if origin is not None and origin != f"http://{self.headers.get('Host')}":
            self.send_json(403, {"error": "Requests from other web sites are refused."})
            return False
        return True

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
    stale = fail_stale_runs(ATTENTION) + pedagogue.fail_stale(pedagogue.DB)
    if stale:
        print(
            f"{stale} role run(s) were cut off when the server last stopped; they can be retried."
        )
    pedagogue.install(Handler)
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}"
    print(f"Attention list: {url}   Pedagogue: {url}/learn   (Ctrl+C to stop)")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
