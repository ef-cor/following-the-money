"""Checks that the decision records, their index and the links in the knowledge repo agree.

The agent reads the index to learn what has been decided, so an index that
disagrees with the records would mislead it. The author reads the records in
Obsidian through their front matter and links, so a missing
property or a broken link would hide a record from the live index or lead nowhere.
"""

import re
from pathlib import Path

PROJECT = Path(__file__).parent.parent
KNOWLEDGE = PROJECT / "knowledge"
DECISIONS = KNOWLEDGE / "decisions"

# A status must be one of these words exactly, or "superseded by" and a record number.
PLAIN_STATUSES = {"proposed", "accepted", "rejected"}
SUPERSEDED = re.compile(r"superseded by (\d{4})")

# The allowed values of the other front matter properties, as the decisions README lists them.
PROPOSERS = {"author", "architect", "Claude Code"}
TOPICS = {"project", "analysis", "tools", "process", "repository"}

# The front matter block at the very top of a record: "---", lines of "key: value", "---".
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)

# A Markdown link or image: the target is what stands in the round brackets.
LINK = re.compile(r"\]\(([^)\s]+)\)")


def record_files() -> list[Path]:
    """Return the record files in number order, leaving out the README and the index."""
    return sorted(DECISIONS.glob("[0-9][0-9][0-9][0-9]-*.md"))


def front_matter(path: Path) -> dict[str, str]:
    """Return a record's front matter as {property: value}.

    Only the simple "key: value" lines the records use are understood, so no YAML
    library is needed.
    """
    match = FRONT_MATTER.match(path.read_text(encoding="utf-8"))
    assert match, f"{path.name} does not start with front matter between two '---' lines"
    pairs = [line.split(": ", 1) for line in match.group(1).splitlines()]
    assert all(len(pair) == 2 for pair in pairs), (
        f"{path.name}: a front matter line is not 'key: value'"
    )
    return {key: value.strip() for key, value in pairs}


def record_statuses() -> dict[str, str]:
    """Return {number: status}, read from the front matter of each record file."""
    statuses: dict[str, str] = {}
    for path in record_files():
        number = path.name[:4]
        assert number not in statuses, f"two records are numbered {number}"
        statuses[number] = front_matter(path)["status"]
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


def test_every_record_has_complete_front_matter() -> None:
    for path in record_files():
        properties = front_matter(path)
        assert set(properties) == {"status", "date", "proposer", "topic"}, path.name
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", properties["date"]), f"{path.name}: date"
        assert properties["proposer"] in PROPOSERS, f"{path.name}: proposer"
        assert properties["topic"] in TOPICS, f"{path.name}: topic"


def test_index_matches_records() -> None:
    rows = index_rows()
    numbers = [number for number, _, _ in rows]
    assert len(numbers) == len(set(numbers)), "the index lists a record twice"
    for _, linked_file, _ in rows:
        assert (DECISIONS / linked_file).exists(), f"the index links to missing {linked_file}"
    assert {number: status for number, _, status in rows} == record_statuses()


def removed_numbers() -> set[str]:
    """Return the numbers listed in the README's "Removed numbers" table.

    A record merged into another or folded into one line in minor-decisions.md is
    deleted, but its number is never reused (decision 0033), so the table keeps it.
    A row looks like:  | 0002 | Old title | merged into [0026](0026-...) |
    Rows start with a plain number, not a link, so index_rows() does not read them.
    """
    text = (DECISIONS / "README.md").read_text(encoding="utf-8")
    assert "\n## Removed numbers\n" in text, "the README has no 'Removed numbers' section"
    section = text.split("\n## Removed numbers\n", 1)[1].split("\n## ", 1)[0]
    return set(re.findall(r"^\| (\d{4}) \|", section, re.MULTILINE))


def test_record_numbers_have_no_gaps() -> None:
    """Every number up to the highest is a record or a removed number, and none is both.

    An old number in a commit message or the AI usage log must lead somewhere: to its
    record, or through the table to where it went. A gap the table does not explain is
    a record deleted by mistake or a number skipped; a number that is both a record and
    removed was reused, which would give old references two meanings.
    """
    records = set(record_statuses())
    removed = removed_numbers()
    both = records & removed
    assert not both, f"numbers that are both a record and removed: {sorted(both)}"
    highest = max(int(number) for number in records | removed)
    expected = {f"{number:04d}" for number in range(1, highest + 1)}
    unexplained = sorted(expected - records - removed)
    assert not unexplained, (
        f"numbers with no record and no row under 'Removed numbers': {unexplained}"
    )


def test_links_in_the_knowledge_repo_lead_to_files_that_exist() -> None:
    """Every relative link in knowledge/ and in README.md must point at an existing file.

    Web addresses and links to a heading in the same file (starting with #) are not
    checked. A [[wikilink]] fails the test, because GitHub does not show it as a link.
    Code is left out first, so that a record can show a link or a wikilink as an example.
    """
    for path in [*KNOWLEDGE.rglob("*.md"), PROJECT / "README.md"]:
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)  # code blocks
        text = re.sub(r"`[^`\n]*`", "", text)  # code within a line
        assert "[[" not in text, f"{path.name} contains a [[wikilink]]"
        for target in LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            file_part = target.split("#")[0]
            assert (path.parent / file_part).exists(), f"{path.name} links to missing {target}"
