"""The Pedagogue's knowledge base and its page, /learn (decision 0036).

The author asks a question on the page. The question is stored in
author/pedagogue.db and the Pedagogue (.claude/agents/pedagogue.md) answers it in
the background, through tools/roles.py. Its answer ends with a concept note: a
short entry on the question's main topic, stored under a slug such as
`ridge-regression`. A later question on the same topic revises that note, so the
knowledge base grows with each question rather than repeating itself. Each
prompt includes the most closely related earlier notes and answers, found with
SQLite's full-text search (FTS5), and the page can search them too.

The database lives in author/, which is not committed (decision 0017), because
it holds one person's questions and answers. It is created on first use.
The attention page's server serves /learn; attention_app.main() calls install().
"""

import re
import sqlite3
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import parse_qs

import roles

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "author" / "pedagogue.db"
PAGE = Path(__file__).resolve().parent / "learn_page.html"

# The line that starts the concept note at the end of an answer (.claude/agents/pedagogue.md).
NOTE_LINE = re.compile(r"^=== NOTE: ([a-z0-9]+(?:-[a-z0-9]+)*) \| (.+?) ===[ \t]*$", re.MULTILINE)

# How many related notes and earlier answers go into a prompt, and how much of
# each. More context helps the Pedagogue stay consistent but makes every run slower.
RELATED_LIMIT = 3
RELATED_CHARS = 4000

# Words too common to say what a question is about, left out of the search.
STOP_WORDS = frozenset(
    [
        "the",
        "and",
        "for",
        "are",
        "was",
        "were",
        "what",
        "why",
        "how",
        "does",
        "did",
        "this",
        "that",
        "with",
        "from",
        "into",
        "about",
        "which",
        "when",
        "where",
        "who",
        "can",
        "could",
        "would",
        "should",
        "will",
        "you",
        "your",
        "our",
        "its",
        "there",
        "their",
        "than",
        "then",
        "have",
        "has",
        "had",
        "not",
        "but",
        "all",
        "any",
        "use",
        "used",
        "using",
    ]
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY,
    asked_at TEXT NOT NULL,
    question TEXT NOT NULL,
    status TEXT NOT NULL,          -- thinking, answered or failed
    answer TEXT,
    note_slug TEXT,                -- the concept note this answer wrote or revised
    error TEXT,
    answered_at TEXT
);
CREATE TABLE IF NOT EXISTS notes (
    slug TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
-- One row per answered question ("question", its id) and per note ("note", its slug).
CREATE VIRTUAL TABLE IF NOT EXISTS search USING fts5(kind UNINDEXED, ref UNINDEXED, title, body);
"""

Runner = Callable[[str, str], str]


class Responder(Protocol):
    """What a route needs from the attention page's request handler."""

    def send(self, status: int, content_type: str, body: bytes) -> None: ...

    def send_json(self, status: int, data: object) -> None: ...


def now() -> str:
    """The current time as the database stores it, to the second."""
    return datetime.now().isoformat(timespec="seconds")


@contextmanager
def opened(db: Path) -> Iterator[sqlite3.Connection]:
    """Open the database, creating it and its tables if needed; commit and close afterwards.

    Each call opens its own connection, so the page's requests and the
    background runs, which are separate threads, never share one.
    """
    db.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db)
    connection.row_factory = sqlite3.Row
    try:
        connection.executescript(SCHEMA)
        with connection:  # commits on success, rolls back on an error
            yield connection
    finally:
        connection.close()


def add_question(question: str, db: Path) -> int:
    """Store a new question as "thinking" and return its id. Raises ValueError if it is empty."""
    if not question.strip():
        raise ValueError("Write a question.")
    with opened(db) as connection:
        cursor = connection.execute(
            "INSERT INTO questions (asked_at, question, status) VALUES (?, ?, 'thinking')",
            (now(), question.strip()),
        )
        return int(cursor.lastrowid or 0)


def match_query(text: str, every_word: bool) -> str:
    """Turn free text into an FTS5 query: each word quoted, so no character is read as syntax.

    With every_word, a match needs all the words; otherwise any one of them, ranked
    by how rare and frequent the words are (FTS5's bm25). Returns "" if no word is left.
    """
    words = [w for w in re.findall(r"\w+", text.lower()) if len(w) > 2 and w not in STOP_WORDS]
    return (" " if every_word else " OR ").join(f'"{word}"' for word in words)


def related(question: str, db: Path, limit: int = RELATED_LIMIT) -> list[dict[str, str]]:
    """The notes and earlier answers that best match a question, best first."""
    query = match_query(question, every_word=False)
    if not query:
        return []
    with opened(db) as connection:
        rows = connection.execute(
            "SELECT kind, ref, title, body FROM search WHERE search MATCH ? ORDER BY rank LIMIT ?",
            (query, limit),
        ).fetchall()
    return [dict(row) for row in rows]


def build_prompt(question: str, context: list[dict[str, str]]) -> str:
    """The text the Pedagogue receives: the question and the related entries, each cut to size."""
    parts = ["The author asks:", question]
    if context:
        parts.append("# Earlier notes and answers that may be related")
        for entry in context:
            if entry["kind"] == "note":
                heading = f"## Note: {entry['title']} (slug: {entry['ref']})"
            else:
                heading = f"## Earlier question: {entry['title']}"
            parts.append(heading + "\n\n" + entry["body"][:RELATED_CHARS])
    return "\n\n".join(parts)


def split_note(answer: str) -> tuple[str, tuple[str, str, str] | None]:
    """Split the Pedagogue's text into the answer and its concept note (slug, title, body).

    The note is everything after the last NOTE line. Without such a line, the
    whole text is the answer and there is no note.
    """
    matches = list(NOTE_LINE.finditer(answer))
    if not matches:
        return answer.strip(), None
    last = matches[-1]
    note_body = answer[last.end() :].strip()
    return answer[: last.start()].strip(), (last.group(1), last.group(2).strip(), note_body)


def save_answer(question_id: int, text: str, db: Path) -> None:
    """Store an answer, write or revise its note, and make both searchable."""
    answer, note = split_note(text)
    with opened(db) as connection:
        row = connection.execute(
            "SELECT question FROM questions WHERE id = ?", (question_id,)
        ).fetchone()
        if row is None:
            return
        connection.execute(
            "UPDATE questions SET status = 'answered', answer = ?, note_slug = ?, error = NULL, "
            "answered_at = ? WHERE id = ?",
            (answer, note[0] if note else None, now(), question_id),
        )
        connection.execute(
            "DELETE FROM search WHERE kind = 'question' AND ref = ?", (str(question_id),)
        )
        connection.execute(
            "INSERT INTO search (kind, ref, title, body) VALUES ('question', ?, ?, ?)",
            (str(question_id), row["question"], answer),
        )
        if note:
            slug, title, body = note
            connection.execute(
                "INSERT INTO notes (slug, title, body, updated_at) VALUES (?, ?, ?, ?) "
                "ON CONFLICT (slug) DO UPDATE SET title = excluded.title, body = excluded.body, "
                "updated_at = excluded.updated_at",
                (slug, title, body, now()),
            )
            connection.execute("DELETE FROM search WHERE kind = 'note' AND ref = ?", (slug,))
            connection.execute(
                "INSERT INTO search (kind, ref, title, body) VALUES ('note', ?, ?, ?)",
                (slug, title, body),
            )


def save_failure(question_id: int, error: str, db: Path) -> None:
    """Mark a question as failed, with the reason the page shows."""
    with opened(db) as connection:
        connection.execute(
            "UPDATE questions SET status = 'failed', error = ? WHERE id = ?", (error, question_id)
        )


def answer_in_background(
    question_id: int, prompt: str, db: Path, runner: Runner = roles.run_role
) -> threading.Thread:
    """Run the Pedagogue on a prompt in a thread that stores the answer or the failure.

    The thread is a daemon: if the server stops, the run is abandoned, and
    fail_stale marks the question failed when the server starts again.
    """

    def work() -> None:
        try:
            text = runner("pedagogue", prompt)
        # Any failure must reach the page; otherwise the question would show "thinking" forever.
        except Exception as failure:  # noqa: BLE001
            save_failure(question_id, str(failure) or type(failure).__name__, db)
        else:
            save_answer(question_id, text, db)

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    return thread


def ask(question: str, db: Path, runner: Runner = roles.run_role) -> int:
    """Store a question, start the Pedagogue on it with related context, and return its id."""
    context = related(question, db)
    question_id = add_question(question, db)
    answer_in_background(question_id, build_prompt(question.strip(), context), db, runner)
    return question_id


def retry(question_id: int, db: Path, runner: Runner = roles.run_role) -> None:
    """Ask a failed question again. Raises ValueError unless the question failed."""
    with opened(db) as connection:
        row = connection.execute(
            "SELECT question, status FROM questions WHERE id = ?", (question_id,)
        ).fetchone()
        if row is None or row["status"] != "failed":
            raise ValueError("Only a failed question can be asked again.")
        connection.execute(
            "UPDATE questions SET status = 'thinking', error = NULL WHERE id = ?", (question_id,)
        )
    context = related(row["question"], db)
    answer_in_background(question_id, build_prompt(row["question"], context), db, runner)


def fail_stale(db: Path) -> int:
    """Mark every question still "thinking" as failed and return how many there were.

    Called when the server starts: a run that was going when the server last
    stopped can no longer report back.
    """
    if not db.exists():
        return 0
    with opened(db) as connection:
        cursor = connection.execute(
            "UPDATE questions SET status = 'failed', "
            "error = 'The page''s server stopped while this was running. Press Retry.' "
            "WHERE status = 'thinking'"
        )
        return cursor.rowcount


def overview(db: Path) -> dict[str, list[dict[str, Any]]]:
    """Every question (newest first) and every note (by title), as the page shows them."""
    with opened(db) as connection:
        questions = connection.execute("SELECT * FROM questions ORDER BY id DESC").fetchall()
        notes = connection.execute("SELECT * FROM notes ORDER BY title COLLATE NOCASE").fetchall()
    return {"questions": [dict(row) for row in questions], "notes": [dict(row) for row in notes]}


def search(text: str, db: Path) -> list[dict[str, str]]:
    """Notes and answered questions that contain every word of `text`, best first.

    Each hit has its kind ("note" or "question"), its reference (a slug or an
    id), its title and a snippet with the matching words between [ and ].
    """
    query = match_query(text, every_word=True)
    if not query:
        return []
    with opened(db) as connection:
        rows = connection.execute(
            "SELECT kind, ref, title, snippet(search, 3, '[', ']', ' … ', 24) AS snippet "
            "FROM search WHERE search MATCH ? ORDER BY rank LIMIT 30",
            (query,),
        ).fetchall()
    return [dict(row) for row in rows]


def install(handler_class: Any, db: Path = DB, runner: Runner = roles.run_role) -> None:
    """Add the Pedagogue's routes to the attention page's handler class.

    GET  /learn               the page
    GET  /api/learn           every question and note
    GET  /api/learn/search?q= notes and answers that contain every word
    POST /api/learn/ask       {"question"}: store it and start the Pedagogue
    POST /api/learn/retry     {"id"}: ask a failed question again

    New dictionaries are assigned, so the routes are added to this class only,
    not to the class it inherits from.
    """

    def page(handler: Responder, query: str) -> None:
        handler.send(200, "text/html; charset=utf-8", PAGE.read_bytes())

    def everything(handler: Responder, query: str) -> None:
        handler.send_json(200, overview(db))

    def find(handler: Responder, query: str) -> None:
        text = parse_qs(query).get("q", [""])[0]
        handler.send_json(200, search(text, db))

    def new_question(handler: Responder, request: dict[str, Any]) -> None:
        handler.send_json(200, {"id": ask(str(request.get("question", "")), db, runner)})

    def again(handler: Responder, request: dict[str, Any]) -> None:
        question_id = request.get("id")
        if not isinstance(question_id, int):
            raise TypeError("Give the question's id as a number.")
        retry(question_id, db, runner)
        handler.send_json(200, {"id": question_id})

    handler_class.extra_get = {
        **handler_class.extra_get,
        "/learn": page,
        "/api/learn": everything,
        "/api/learn/search": find,
    }
    handler_class.extra_post = {
        **handler_class.extra_post,
        "/api/learn/ask": new_question,
        "/api/learn/retry": again,
    }
