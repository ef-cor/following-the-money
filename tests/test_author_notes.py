"""Checks the author's attention list against the decision records and the briefs.

The folder author/ holds what is written for the author to read. It is not
committed (decision 0017), so on a fresh copy of the repository and in
continuous integration it does not exist, and every test in this file is skipped.
"""

import re
from pathlib import Path

import pytest

# Works without a package because pytest puts the tests folder on the import path.
from test_knowledge import record_statuses

# The top-level folder author/, next to tests/.
AUTHOR = Path(__file__).parent.parent / "author"

# pytest applies whatever is assigned to this name to every test in the file.
pytestmark = pytest.mark.skipif(not AUTHOR.exists(), reason="author/ is not committed")

# A brief's "Read by the author" line must say "not yet" or "yes," and a date.
READ_LINE = re.compile(r"^- Read by the author: (not yet|yes, \d{4}-\d{2}-\d{2})$", re.MULTILINE)


def attention_section(heading: str, folder: str) -> set[str]:
    """Return the four-digit numbers linked under one heading of the attention list.

    Only numbers written as a link, like [0014](briefs/0014-title.md), are
    counted, so a year such as 2026 in the text is not mistaken for a number.
    Each link must point into the given folder, at a file that exists and
    whose name starts with the same number.
    """
    attention = AUTHOR / "attention.md"
    assert attention.exists(), "author/ exists but author/attention.md is missing"
    text = attention.read_text(encoding="utf-8")
    assert heading in text, f"attention.md has no section '{heading}'"
    after_heading = text.split(heading)[1]
    # The section ends where the next "## " heading starts.
    section = after_heading.split("\n## ")[0]

    numbers = set()
    for number, target in re.findall(r"\[(\d{4})\]\((.+?)\)", section):
        assert target.startswith(f"{folder}{number}-"), f"[{number}] should link into {folder}"
        assert (AUTHOR / target).exists(), f"[{number}] links to missing {target}"
        numbers.add(number)
    return numbers


def brief_read_states() -> dict[str, str]:
    """Return {number: "not yet" or "yes, <date>"} for each brief."""
    states: dict[str, str] = {}
    for path in sorted((AUTHOR / "briefs").glob("[0-9][0-9][0-9][0-9]-*.md")):
        number = path.name[:4]
        assert number not in states, f"two briefs are numbered {number}"
        lines = READ_LINE.findall(path.read_text(encoding="utf-8"))
        assert len(lines) == 1, f"{path.name} needs exactly one valid 'Read by the author' line"
        states[number] = lines[0]
    return states


def test_attention_list_shows_exactly_the_proposed_decisions() -> None:
    proposed = {number for number, status in record_statuses().items() if status == "proposed"}
    listed = attention_section("## Decisions waiting for your answer", "../knowledge/decisions/")
    assert listed == proposed


def test_attention_list_shows_exactly_the_unread_briefs() -> None:
    unread = {number for number, state in brief_read_states().items() if state == "not yet"}
    assert attention_section("## Briefs you have not read", "briefs/") == unread
