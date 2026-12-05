"""Checks that the knowledge repo agrees with itself.

The agent reads the decision index to learn what has been decided, and the
author reads the attention list to learn what needs them. Either one being
out of date would mislead its reader, so these tests compare them with the
files they summarise.
"""

import re
from pathlib import Path

KNOWLEDGE = Path(__file__).parent.parent / "knowledge"
DECISIONS = KNOWLEDGE / "decisions"
BRIEFS = KNOWLEDGE / "briefs"

# A status must be one of these words exactly, or "superseded by" and a record number.
PLAIN_STATUSES = {"proposed", "accepted", "rejected"}
SUPERSEDED = re.compile(r"superseded by (\d{4})")

# A brief's "Read by the author" line must say one of these.
READ_LINE = re.compile(r"^- Read by the author: (not yet|yes, \d{4}-\d{2}-\d{2})$", re.MULTILINE)


def record_statuses() -> dict[str, str]:
    """Return {number: status}, read from the Status line of each record file."""
    statuses: dict[str, str] = {}
    for path in sorted(DECISIONS.glob("[0-9][0-9][0-9][0-9]-*.md")):
        number = path.name[:4]
        assert number not in statuses, f"two records are numbered {number}"
        lines = re.findall(r"^- Status: (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE)
        assert len(lines) == 1, f"{path.name} needs exactly one Status line, found {len(lines)}"
        statuses[number] = lines[0].strip()
    return statuses


def index_rows() -> list[tuple[str, str, str]]:
    """Return (number, linked file, status) for each row of the index table in the README.

    A row looks like:  | [0007](0007-six-asset-classes.md) | Six asset classes | accepted |
    The pattern picks out the number in square brackets, the file name in round
    brackets and the last column. The middle column, the title, is skipped.
    """
    text = (DECISIONS / "README.md").read_text(encoding="utf-8")
    return re.findall(r"^\| \[(\d{4})\]\((.+?)\) \| .+? \| (.+?) \|$", text, re.MULTILINE)


def attention_section(heading: str) -> set[str]:
    """Return the four-digit numbers linked under one heading of the attention list.

    Only numbers written as a link, like [0014](...), are counted, so a year
    such as 2026 in the text is not mistaken for a record number.
    """
    text = (KNOWLEDGE / "attention.md").read_text(encoding="utf-8")
    assert heading in text, f"attention.md has no section '{heading}'"
    after_heading = text.split(heading)[1]
    # The section ends where the next "## " heading starts.
    section = after_heading.split("\n## ")[0]
    return set(re.findall(r"\[(\d{4})\]\(", section))


def brief_read_states() -> dict[str, str]:
    """Return {number: "not yet" or "yes, <date>"} for each brief."""
    states: dict[str, str] = {}
    for path in sorted(BRIEFS.glob("[0-9][0-9][0-9][0-9]-*.md")):
        number = path.name[:4]
        assert number not in states, f"two briefs are numbered {number}"
        lines = READ_LINE.findall(path.read_text(encoding="utf-8"))
        assert len(lines) == 1, f"{path.name} needs exactly one valid 'Read by the author' line"
        states[number] = lines[0]
    return states


def test_every_record_has_an_allowed_status() -> None:
    statuses = record_statuses()
    for number, status in statuses.items():
        superseded = SUPERSEDED.fullmatch(status)
        if superseded:
            assert superseded.group(1) in statuses, f"{number}: superseded by a missing record"
        else:
            assert status in PLAIN_STATUSES, f"{number}: unknown status '{status}'"


def test_index_matches_records() -> None:
    rows = index_rows()
    numbers = [number for number, _, _ in rows]
    assert len(numbers) == len(set(numbers)), "the index lists a record twice"
    for _, linked_file, _ in rows:
        assert (DECISIONS / linked_file).exists(), f"the index links to missing {linked_file}"
    assert {number: status for number, _, status in rows} == record_statuses()


def test_record_numbers_have_no_gaps() -> None:
    numbers = [int(number) for number in record_statuses()]
    assert numbers == list(range(1, len(numbers) + 1))


def test_attention_list_shows_exactly_the_proposed_decisions() -> None:
    proposed = {number for number, status in record_statuses().items() if status == "proposed"}
    assert attention_section("## Decisions waiting for your answer") == proposed


def test_attention_list_shows_exactly_the_unread_briefs() -> None:
    unread = {number for number, state in brief_read_states().items() if state == "not yet"}
    assert attention_section("## Briefs you have not read") == unread
