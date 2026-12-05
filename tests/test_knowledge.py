"""Checks that the decision records and their index agree.

The agent reads the index to learn what has been decided, so an index that
disagrees with the records would mislead it.
"""

import re
from pathlib import Path

DECISIONS = Path(__file__).parent.parent / "knowledge" / "decisions"

# A status must be one of these words exactly, or "superseded by" and a record number.
PLAIN_STATUSES = {"proposed", "accepted", "rejected"}
SUPERSEDED = re.compile(r"superseded by (\d{4})")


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
