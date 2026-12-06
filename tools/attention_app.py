"""Local web pages for everything that needs the author (decisions 0029, 0036 and 0038).

Start it with `uv run python tools/attention_app.py`. It opens
http://127.0.0.1:8765 in the browser; stop it with Ctrl+C. A different port can
be given as the first argument.

Each role has its own page (decision 0038), all drawn by attention_page.html:

- `/` is the author's: what needs the author on every page, the ideas at the
  author's stage, and where every idea stands.
- `/architect` shows the Architect's work: what it is doing while it plans, its
  plans, and the decision points in each plan, where the author picks an option.
- `/marquee` shows the Marquee's reviews, one card per objection, where the
  author agrees, disagrees and replies, and the Marquee answers.
- `/builder` shows the ideas with the go-ahead and the Builder's own items:
  decisions waiting, things to do, older records, what was not verified.
- `/learn` is the Pedagogue's page (tools/pedagogue.py).

Ideas move through the four roles of decision 0036. The author writes an idea
(or the Builder, the main Claude Code session, proposes one), and every move is
the author's: send it to the Architect for a plan, to the Marquee for critique,
give the go-ahead, or drop it. When an idea reaches the Architect's or the
Marquee's stage, the server runs that role in the background (tools/roles.py,
decision 0037) and adds its answer to the idea's thread. An answer may end with
points: the Architect's decision points, each with options, or the Marquee's
objections. The author answers points one by one; the answers wait on the idea
and travel with the author's next move to the next role. An idea with the
go-ahead waits at "build" until the Builder picks it up; the hook
.claude/hooks/new_answers.py tells the Builder.

The Builder's other items in author/attention.json are answered with an option
and a comment; the answer is saved under "answers" and the hook passes it on.
Decisions waiting for the author are read from knowledge/decisions/ on every
request: every record whose status is `proposed`.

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
from typing import Any, ClassVar, Protocol

import pedagogue
import roles

ROOT = Path(__file__).resolve().parent.parent
DECISIONS = ROOT / "knowledge" / "decisions"
ATTENTION = ROOT / "author" / "attention.json"
TOOLS = Path(__file__).resolve().parent
PAGE = TOOLS / "attention_page.html"
PAGE_SCRIPT = TOOLS / "attention_page.js"
# Script helpers and styles shared by these pages and the Pedagogue's page.
COMMON_SCRIPT = TOOLS / "page_common.js"
COMMON_STYLE = TOOLS / "page_common.css"

# An uncommon port, so the page rarely clashes with another local server.
PORT = 8765

# The role pages, by their path. All are drawn by the same page file, which
# reads its path to know which role it shows.
PAGES = {"/": "author", "/architect": "architect", "/marquee": "marquee", "/builder": "builder"}

# The kinds of item. "decision" items come from the records and "question" items
# from the open questions (FROM_KNOWLEDGE); the other kinds are kept in
# author/attention.json.
KINDS = ("decision", "question", "idea", "action", "later", "older-record", "not-verified")
FROM_KNOWLEDGE = ("decision", "question")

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
        "Reply to Marquee": "marquee",
        "Back to Architect": "architect",
        "Back to me": "author",
        "Drop": "dropped",
    },
    "build": {},
    "done": {},
    "dropped": {},
}

# Moves that ask a role to work again on what the author said, so they need a
# comment or at least one answer to the role's points.
NEEDS_INPUT = {"Revise", "Reply to Marquee"}

# Runs the role of the current stage again after its run failed.
RETRY = "Retry"

# The role that works at a stage. The other stages wait for the author or the Builder.
ROLE_AT = {"architect": "architect", "marquee": "marquee"}

# The page each stage's ideas are shown on. Ideas with no entry here are the author's.
PAGE_OF_STAGE = {
    "architect": "architect",
    "marquee": "marquee",
    "build": "builder",
    "done": "builder",
}

# Stages after which nothing more happens to an idea.
FINISHED = ("done", "dropped")

# The Marquee's verdicts. The first line of its answer names one (.claude/agents/marquee.md).
VERDICT = re.compile(r"^\W*Verdict:\W*(GO WITH CONDITIONS|NO-GO|GO)\b", re.IGNORECASE)

# A role's points: JSON in a fenced block marked "points" at the end of its answer
# (the formats are in .claude/agents/architect.md and marquee.md).
POINTS_BLOCK = re.compile(r"```points[ \t]*\r?\n(.*?)\r?\n[ \t]*```", re.DOTALL)

# The fields a point may have, by role. Everything else in the block is ignored.
POINT_FIELDS = {
    "architect": ("id", "title", "body", "recommended"),
    "marquee": ("id", "title", "body", "severity", "where", "fix", "status", "reply"),
}

# How serious a Marquee objection is; a "condition" must be met before building.
SEVERITIES = ("condition", "concern", "note")

# Where a Marquee objection stands after the author's replies.
STATUSES = ("open", "met", "withdrawn")

# The author's stance on a Marquee objection.
STANCES = ("Agree", "Disagree")

# How many of a running role's latest steps are kept for the page to show.
ACTIVITY_KEPT = 12

# Each role's name as the prompt and the page write it.
ROLE_NAMES = {
    "author": "The author",
    "architect": "The Architect",
    "marquee": "The Marquee",
    "builder": "The Builder",
}

# A record's front matter: the block between the first two "---" lines.
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)

# A record is waiting for the author when its front matter has exactly this line.
PROPOSED = re.compile(r"^status: proposed$", re.MULTILINE)

# An open question in knowledge/open-questions.md starts a line with its number
# and its title in bold: "12. **The prediction model.** What it predicts is ...".
QUESTION = re.compile(r"^(\d+)\. \*\*(.+?)\*\*\s*(.*)$")

# A Markdown link, whose text alone is kept in a question's title.
LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")

# Every read-modify-write of the attention file happens under this lock. The
# page's requests and the background role runs are threads of the same server,
# and two of them saving at once would lose one change.
LOCK = threading.Lock()


class Runner(Protocol):
    """Something that runs a role on a prompt and returns its answer.

    roles.run_role in the server, a stand-in in the tests. It passes a sentence
    for each step of its work to `on_activity`, if given.
    """

    def __call__(
        self, role: str, prompt: str, *, on_activity: Callable[[str], None] | None = None
    ) -> str: ...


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


def open_questions(questions_file: Path) -> list[dict[str, Any]]:
    """Return one item for each open question in knowledge/open-questions.md.

    Only the author settles open questions (CLAUDE.md), so they are shown on the
    author's page, read from the file on every request like the proposed
    decisions. A question runs from its numbered line to the next one; lines
    before the first question are the file's introduction. The id is
    "question-" and its number, which is never reused. No file, no questions.
    """
    if not questions_file.exists():
        return []
    items: list[dict[str, Any]] = []
    for line in questions_file.read_text(encoding="utf-8").splitlines():
        start = QUESTION.match(line)
        if start:
            number, title, rest = start.groups()
            items.append(
                {
                    "id": f"question-{number}",
                    "kind": "question",
                    "title": f"{number}. " + LINK.sub(r"\1", title).rstrip("."),
                    "body": rest,
                    "options": [],
                    "done": False,
                }
            )
        elif items and line.strip():
            items[-1]["body"] += "\n" + line
    return items


def page_of(item: dict[str, Any]) -> str:
    """The role page an item is shown on.

    An idea by its stage, an open question on the author's (only the author
    settles them), every other item on the Builder's.
    """
    if item["kind"] == "question":
        return "author"
    if item["kind"] != "idea":
        return "builder"
    return PAGE_OF_STAGE.get(item["stage"], "author")


def needs_author(item: dict[str, Any], answers: dict[str, Any]) -> bool:
    """Whether the author has something to do on this item now.

    An idea needs the author at the author's stage, and at the Architect's or
    the Marquee's once the role has answered or its run has failed. Another item
    needs the author until it is done, unless the author's answer still waits for
    the Builder. What was not verified is for reading only. An open question
    waits until the author is ready to settle it, so it needs the author only
    once the Builder has replied to an answer.
    """
    if item.get("done"):
        return False
    if item["kind"] == "idea":
        run = item.get("run")
        if run:
            return bool(run["status"] == "failed")
        return item["stage"] in ("author", "architect", "marquee")
    if item["kind"] == "not-verified":
        return False
    answer = answers.get(item["id"])
    if item["kind"] == "question":
        return bool(answer and answer.get("handled"))
    return answer is None or bool(answer.get("handled"))


def load(attention_file: Path, decisions_folder: Path) -> dict[str, Any]:
    """Return everything the pages show.

    Proposed decisions and open questions first, both read from the knowledge
    repo (the open questions from open-questions.md next to the decisions
    folder), then the attention file's items, each marked with
    its page and whether it needs the author; for each page, how many items need
    the author and how many roles are working; the answers; and the moves, so
    that the page offers exactly the buttons the server accepts.
    """
    data = read_attention(attention_file)
    questions = open_questions(decisions_folder.parent / "open-questions.md")
    items = proposed_decisions(decisions_folder) + questions + data["items"]
    counts = {page: {"needs_you": 0, "working": 0} for page in PAGES.values()}
    for item in items:
        item["page"] = page_of(item)
        item["needs_author"] = needs_author(item, data["answers"])
        counts[item["page"]]["needs_you"] += item["needs_author"]
        run = item.get("run")
        if item["kind"] == "idea" and run and run["status"] == "running":
            counts[item["page"]]["working"] += 1
    return {
        "items": items,
        "answers": data["answers"],
        "pages": counts,
        "moves": MOVES,
        "needs_input": sorted(NEEDS_INPUT),
        "stances": list(STANCES),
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


# ---------- the roles' points and the author's answers to them ----------


def clean_point(entry: object, role: str) -> dict[str, Any] | None:
    """Keep the fields of one point that the role may give, as text. None without an id or title.

    An Architect's point may have options, each with a key and a label and an
    optional detail, and the key it recommends; a recommendation that names no
    option is dropped. A Marquee's objection has a severity and a status; an
    unknown severity counts as "concern" and an unknown status as "open".
    """
    if not isinstance(entry, dict):
        return None
    point: dict[str, Any] = {
        field: str(entry[field]).strip()
        for field in POINT_FIELDS[role]
        if entry.get(field) not in (None, "")
    }
    if not point.get("id") or not point.get("title"):
        return None
    if role == "architect":
        options = [
            {field: str(option.get(field) or "").strip() for field in ("key", "label", "detail")}
            for option in entry.get("options") or []
            if isinstance(option, dict) and option.get("key") and option.get("label")
        ]
        if options:
            point["options"] = options
        if point.get("recommended") not in [option["key"] for option in options]:
            point.pop("recommended", None)
    else:
        point["severity"] = point.get("severity", "").lower()
        point["status"] = point.get("status", "").lower()
        if point["severity"] not in SEVERITIES:
            point["severity"] = "concern"
        if point["status"] not in STATUSES:
            point["status"] = "open"
    return point


def parse_points(answer: str, role: str) -> tuple[str, list[dict[str, Any]], str]:
    """Split a role's answer into its Markdown text and its points.

    The points are the JSON in the answer's last ```points block: an object with
    a list under "points", or the list itself. Returns (text, points, problem).
    The block is taken out of the text, because the page shows the points as
    cards. If the block cannot be read, the text keeps it, so nothing the role
    wrote is lost, and `problem` says why. A point without an id or a title, or
    with an id used before, is left out and counted in `problem`. Only the
    Architect and the Marquee give points; for other roles nothing is parsed.
    """
    blocks = list(POINTS_BLOCK.finditer(answer))
    if role not in POINT_FIELDS or not blocks:
        return answer.strip(), [], ""
    block = blocks[-1]
    text = (answer[: block.start()] + answer[block.end() :]).strip()
    try:
        raw = json.loads(block.group(1))
    except json.JSONDecodeError as error:
        return answer.strip(), [], f"The points could not be read: {error}."
    if isinstance(raw, dict):
        raw = raw.get("points")
    if not isinstance(raw, list):
        return answer.strip(), [], "The points block holds no list of points."
    points: list[dict[str, Any]] = []
    for entry in raw:
        point = clean_point(entry, role)
        if point is not None and point["id"] not in {earlier["id"] for earlier in points}:
            points.append(point)
    left_out = len(raw) - len(points)
    problem = f"{left_out} point(s) could not be read and are left out." if left_out else ""
    return text, points, problem


def open_answer(item: dict[str, Any]) -> dict[str, Any] | None:
    """The role's answer the author can answer point by point now, or None.

    It is the idea's last thread entry, if that comes from the role of the
    idea's stage and no run is going or has failed since.
    """
    role = ROLE_AT.get(item["stage"])
    thread = item["thread"]
    if role and thread and thread[-1]["role"] == role and not item.get("run"):
        found: dict[str, Any] = thread[-1]
        return found
    return None


def respond(
    item_id: str, point_id: str, choice: str, text: str, attention_file: Path
) -> dict[str, Any]:
    """Save the author's answer to one point of the plan or review in front of them.

    For an Architect's point, `choice` is the key of one of its options, or empty
    when the text describes another approach. For a Marquee's objection it is
    "Agree" or "Disagree", or empty. An empty choice with an empty text takes the
    answer back. The answers wait on the idea (under "responses") until the
    author's next move, which carries them to the next role. Returns all the
    idea's waiting answers. Raises ValueError when there is no plan or review to
    answer, no such point, or a choice the point does not offer.
    """
    with LOCK:
        data = read_attention(attention_file)
        item = find_idea(data, item_id)
        answer = open_answer(item)
        if answer is None:
            raise ValueError("There is no plan or review to answer on this idea now.")
        point = next((p for p in answer.get("points", []) if p["id"] == point_id), None)
        if point is None:
            raise ValueError(f"There is no point {point_id!r} to answer.")
        if answer["role"] == "architect":
            allowed = [option["key"] for option in point.get("options", [])]
        else:
            allowed = list(STANCES)
        if choice and choice not in allowed:
            raise ValueError(f"{choice!r} is not an option for {point_id}.")
        responses: dict[str, Any] = item.setdefault("responses", {})
        if choice or text.strip():
            responses[point_id] = {"choice": choice, "text": text.strip(), "at": now()}
        else:
            responses.pop(point_id, None)
        write_attention(data, attention_file)
    return responses


def with_defaults(answer: dict[str, Any], responses: dict[str, Any]) -> dict[str, Any]:
    """The author's answers, plus the Architect's recommendation for every point left unanswered.

    Marked "default", so the next role and the Builder know the author did not
    pick it but let it stand. A Marquee's objection gets no default.
    """
    if answer["role"] != "architect":
        return dict(responses)
    filled = dict(responses)
    for point in answer.get("points", []):
        if point["id"] not in filled and point.get("recommended"):
            filled[point["id"]] = {"choice": point["recommended"], "text": "", "default": True}
    return filled


def move(item_id: str, action: str, comment: str, attention_file: Path) -> dict[str, Any]:
    """Apply one of the author's moves to an idea and return the idea as it is now.

    The move, the comment and the author's answers to the role's points are
    added to the idea's thread; moving on from a plan also lets the Architect's
    recommendation stand for every point the author did not answer
    (with_defaults). If the new stage has a role, the idea gets a run marked
    "running"; the caller starts it with run_in_background. Raises ValueError for
    a move the idea's stage does not offer, a move that needs the author's input
    and has none, Retry without a failed run, and any move but Drop while a role
    is still working.
    """
    with LOCK:
        data = read_attention(attention_file)
        item = find_idea(data, item_id)
        stage, run = item["stage"], item.get("run")
        responses = item.get("responses") or {}
        if run and run["status"] == "running" and action != "Drop":
            raise ValueError(f"{ROLE_NAMES[run['role']]} is still working on it.")
        if action == RETRY:
            if not run or run["status"] != "failed":
                raise ValueError("There is no failed run to retry.")
            new_stage = stage
        elif action in MOVES[stage]:
            if action in NEEDS_INPUT and not comment.strip() and not responses:
                raise ValueError("Write a comment or answer a point, saying what to change.")
            new_stage = MOVES[stage][action]
        else:
            raise ValueError(f"{action!r} is not possible at the {stage} stage.")
        entry: dict[str, Any] = {
            "role": "author",
            "at": now(),
            "action": action,
            "text": comment.strip(),
        }
        answered = open_answer(item)
        if answered and action != "Drop":
            responses = with_defaults(answered, responses)
        if responses:
            entry["responses"] = responses
        item.pop("responses", None)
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


# ---------- what a role receives ----------


def describe_points(points: list[dict[str, Any]], role: str) -> str:
    """A role's points as Markdown, for the prompt of the next role."""
    lines = ["### Points for the author" if role == "architect" else "### Objections"]
    for point in points:
        if role == "architect":
            lines.append(f"- **{point['id']}: {point['title']}** {point.get('body', '')}".rstrip())
            for option in point.get("options", []):
                note = " (recommended)" if option["key"] == point.get("recommended") else ""
                detail = f": {option['detail']}" if option["detail"] else ""
                lines.append(f"  - {option['key']}. {option['label']}{detail}{note}")
        else:
            parts = [
                f"- **{point['id']}** [{point['severity']}, {point['status']}] {point['title']}"
            ]
            for field, label in (("where", "Where"), ("body", "Why"), ("fix", "Fix")):
                if point.get(field):
                    parts.append(f"{label}: {point[field]}")
            if point.get("reply"):
                parts.append(f"Your reply to the author: {point['reply']}")
            lines.append(" ".join(parts))
    return "\n".join(lines)


def describe_responses(responses: dict[str, Any], points: list[dict[str, Any]]) -> str:
    """The author's answers to a role's points as Markdown, naming each chosen option."""
    by_id = {point["id"]: point for point in points}
    lines = ["The author's answers to the points:"]
    for point_id, response in responses.items():
        point = by_id.get(point_id, {})
        labels = {option["key"]: option["label"] for option in point.get("options", [])}
        choice = response.get("choice", "")
        said = point_id
        if choice:
            said += f" → {choice}" + (f" ({labels[choice]})" if choice in labels else "")
        if response.get("default"):
            said += ": the recommendation, left as it was"
        if response.get("text"):
            said += f": {response['text']}"
        lines.append(f"- {said}")
    return "\n".join(lines)


def build_prompt(item: dict[str, Any], role: str) -> str:
    """The text a role receives: the idea, everything said about it so far, and its task.

    The roles' points and the author's answers to them are written out in
    Markdown. The Marquee sees the Architect's plans but nothing of how the
    Architect arrived at them: a run's answer is its only output. When the
    latest role answer is the Marquee's own review, the Marquee is asked to
    answer the author's replies rather than to review afresh.
    """
    parts = [
        f"{ROLE_NAMES[role]}: below is an idea from the author's attention page (decision 0036).",
        f"# The author's idea: {item['title']}",
        item["body"] or "(no description beyond the title)",
    ]
    if item["thread"]:
        parts.append("# What has happened so far, oldest first")
    points: list[dict[str, Any]] = []  # the latest role answer's points
    last_role = ""  # who gave the latest role answer
    for entry in item["thread"]:
        if entry["role"] == "author":
            section = [f"## The author, {entry['at']}: {entry['action']}"]
            if entry["text"]:
                section.append(entry["text"])
            if entry.get("responses"):
                section.append(describe_responses(entry["responses"], points))
            parts.append("\n\n".join(section))
        else:
            points, last_role = entry.get("points", []), entry["role"]
            section = [f"## {ROLE_NAMES[entry['role']]}, {entry['at']}", entry["text"]]
            if points:
                section.append(describe_points(points, entry["role"]))
            parts.append("\n\n".join(section))
    if role == "architect":
        task = (
            "Write your plan for this idea, as your instructions describe, with the author's "
            "decision points in a points block at the end. If you wrote a plan before, follow the "
            "author's answers to its points and answer every comment and objection that came after it."
        )
    elif last_role == "marquee":
        task = (
            "The author has answered your review above. Reason with each answer as your "
            "instructions describe: reply to it in that objection's reply, keep or withdraw the "
            "objection, and list every objection again with its current status in the points "
            "block. Your first line is the verdict, given again."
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


# ---------- running a role ----------


def note_activity(item_id: str, run_id: str, text: str, attention_file: Path) -> None:
    """Add one step to a running role's activity, which the page shows while it works.

    Keeps the latest ACTIVITY_KEPT steps and counts all of them. Ignored when the
    run is no longer the idea's run, as in finish_run.
    """
    with LOCK:
        data = read_attention(attention_file)
        try:
            item = find_idea(data, item_id)
        except ValueError:
            return
        run = item.get("run")
        if not run or run["id"] != run_id or run["status"] != "running":
            return
        run["steps"] = run.get("steps", 0) + 1
        run["activity"] = [*run.get("activity", []), {"at": now(), "text": text}][-ACTIVITY_KEPT:]
        write_attention(data, attention_file)


def finish_run(item_id: str, run_id: str, answer: str, error: str, attention_file: Path) -> None:
    """Record how a role run ended: its answer in the thread, or the error on the run.

    The answer's points are stored with it (parse_points), and the Marquee's
    verdict. Ignored if the idea has moved on since the run started (it was
    dropped, or it is a different run now), so a late answer never reopens an idea.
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
            text, points, problem = parse_points(answer, run["role"])
            entry: dict[str, Any] = {"role": run["role"], "at": now(), "text": text}
            if points:
                entry["points"] = points
            if problem:
                entry["points_problem"] = problem
            if run["role"] == "marquee":
                entry["verdict"] = verdict_of(text)
            item["thread"].append(entry)
            item["run"] = None
        write_attention(data, attention_file)


def run_in_background(
    item: dict[str, Any], attention_file: Path, runner: Runner = roles.run_role
) -> threading.Thread:
    """Start the idea's running role in a thread and return the thread.

    Each step the role reports is saved on the run (note_activity). The thread
    is a daemon: if the server stops, the run is abandoned, and fail_stale_runs
    marks it failed when the server starts again.
    """
    run = item["run"]
    prompt = build_prompt(item, run["role"])

    def activity(text: str) -> None:
        note_activity(item["id"], run["id"], text, attention_file)

    def work() -> None:
        try:
            answer = runner(run["role"], prompt, on_activity=activity)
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
    """Answers the pages' requests.

    GET  / /architect /marquee /builder   the role pages (one page file, PAGES)
    GET  /attention.js, /common.js, /common.css   their script and shared helpers
    GET  /api/items    the items, answers, page counts and moves, as JSON
    POST /api/answer   an answer to a non-idea item: {"id", "choice", "text"}
    POST /api/idea     a new idea: {"title", "body"}
    POST /api/move     one of the author's moves: {"id", "action", "comment"}
    POST /api/respond  an answer to one point: {"id", "point", "choice", "text"}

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

    # Files served as they are: path -> (file, content type).
    STATIC: ClassVar[dict[str, tuple[Path, str]]] = {
        "/attention.js": (PAGE_SCRIPT, "text/javascript; charset=utf-8"),
        "/common.js": (COMMON_SCRIPT, "text/javascript; charset=utf-8"),
        "/common.css": (COMMON_STYLE, "text/css; charset=utf-8"),
    }

    def do_GET(self) -> None:
        if not self.addressed_to_this_computer():
            return
        path, _, query = self.path.partition("?")
        if path in PAGES:
            self.send(200, "text/html; charset=utf-8", PAGE.read_bytes())
        elif path in self.STATIC:
            file, content_type = self.STATIC[path]
            self.send(200, content_type, file.read_bytes())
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

            def field(name: str) -> str:
                return str(request.get(name, ""))

            if self.path == "/api/answer":
                result: Any = save_answer(
                    field("id"),
                    field("choice"),
                    field("text"),
                    self.attention_file,
                    self.decisions_folder,
                )
            elif self.path == "/api/idea":
                result = create_idea(field("title"), field("body"), self.attention_file)
            elif self.path == "/api/move":
                result = move(field("id"), field("action"), field("comment"), self.attention_file)
                if result["run"]:
                    run_in_background(result, self.attention_file, self.runner)
            elif self.path == "/api/respond":
                result = respond(
                    field("id"), field("point"), field("choice"), field("text"), self.attention_file
                )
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
    print(f"Attention pages: {url}   Pedagogue: {url}/learn   (Ctrl+C to stop)")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
