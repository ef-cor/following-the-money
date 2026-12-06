"""Writes the briefing: an LLM turns the computed numbers into a short text for business readers.

    uv run python -m following_money.briefing            write a briefing with Claude
    uv run python -m following_money.briefing --dry-run  save only what Claude would be given

The product of the project (decisions 0008, 0032, 0041 and 0043). The steps:

1. facts.facts() computes the numbers from data/raw/ and results/;
2. evidence.policy_events() reads the dated rate decisions, and evidence.between()
   picks those of the latest months and those of the whole period (retrieval);
3. user_message() puts both into one message;
4. a Writer writes the text. The default, claude_code(), runs Claude Opus 5.5
   through the installed Claude Code program, with the system prompt in
   prompts/<PROMPT_VERSION>.md and nothing else: no tools, no settings, no
   CLAUDE.md;
5. check() looks for the faults a program can find without reading for meaning:
   missing sections, a missing note, citations of decisions not in the evidence;
6. save() writes the briefing, the exact message, and a record of the model,
   the prompt version, the cost and the problems found, to
   briefings/<briefing month>_<time>/. git does not track briefings/, because
   the facts are downloaded values (minor-decisions.md, 2026-12-06).

A changed prompt is a new file with a new version (briefing-v2.md), so that
every saved briefing names the prompt that wrote it.
"""

import argparse
import calendar
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from following_money import dataset, evidence, facts, sources

ROOT = Path(__file__).resolve().parent.parent
BRIEFINGS = ROOT / "briefings"
PROMPTS = Path(__file__).resolve().parent / "prompts"
PROMPT_VERSION = "briefing-v2"
MODEL = "claude-opus-5-5"

# How many months before the briefing month count as "the latest months" for
# the evidence. Two, so a decision can be seen before the moves it may explain.
RECENT_EVIDENCE_MONTHS = 2

NOT_ADVICE = "Output of a model built for a university course. Not investment advice."

# A citation of a decision in the text, such as "(Fed, 2022-03-17)". The brackets
# are not required, so a combined "(Fed, 2022-03-17; ECB, 2022-07-27)" is caught too.
CITATION = re.compile(r"\b(Fed|ECB),\s*(\d{4}-\d{2}-\d{2})")

# Word counts outside these bounds are reported; the prompt asks for 450 to 750.
WORDS = (300, 1000)

# Variables a Claude Code session sets for the programs it starts. A briefing
# started from inside a session must not run as part of it (tools/roles.py
# removes the same ones).
SESSION_VARIABLES = re.compile(
    r"^(CLAUDECODE|CLAUDE_PID|CLAUDE_EFFORT|CLAUDE_CODE_.*|CLAUDE_AGENT_SDK_.*)$"
)


@dataclass(frozen=True)
class Written:
    """What a Writer returns: the text, the model that wrote it, and the cost if known."""

    text: str
    model: str
    cost_usd: float | None


# A Writer takes the system prompt and the message and returns the briefing.
# The tests pass a stand-in; claude_code() makes the real one.
Writer = Callable[[str, str], Written]


def system_prompt(version: str = PROMPT_VERSION) -> str:
    """The system prompt of the given version, from prompts/<version>.md."""
    return (PROMPTS / f"{version}.md").read_text(encoding="utf-8")


def month_in_words(month: str) -> str:
    """ "2026-11" as "November 2026", the form the briefing uses."""
    period = pd.Period(month, freq="M")
    return f"{calendar.month_name[period.month]} {period.year}"


def headings(fact_sheet: dict[str, Any]) -> list[str]:
    """The headings a briefing must have, in order, as the prompt asks for them."""
    return [
        f"# Briefing: {month_in_words(fact_sheet['briefing_month'])}",
        "## The latest month",
        f"## Since {fact_sheet['start'][:4]}",
        "## What the model expects",
        "## What the evidence does not show",
    ]


def evidence_periods(
    fact_sheet: dict[str, Any], events: list[evidence.PolicyEvent]
) -> tuple[list[evidence.PolicyEvent], list[evidence.PolicyEvent]]:
    """The decisions of the latest months and those of the whole period: the retrieval step.

    The latest months run from the first day of RECENT_EVIDENCE_MONTHS before
    the briefing month to today, so decisions taken after the last month with
    data are included too. The whole period runs from the start month to today.
    """
    today = dt.date.fromisoformat(fact_sheet["today"])
    month = pd.Period(fact_sheet["briefing_month"], freq="M")
    recent_from = (month - RECENT_EVIDENCE_MONTHS).start_time.date()
    start_from = pd.Period(fact_sheet["start"], freq="M").start_time.date()
    return (
        evidence.between(events, recent_from, today),
        evidence.between(events, start_from, today),
    )


def event_lines(events: list[evidence.PolicyEvent]) -> str:
    """The decisions as a bulleted list, one line each, or a line saying there were none."""
    if not events:
        return "- none"
    return "\n".join(f"- {event.describe()}" for event in events)


def user_message(
    fact_sheet: dict[str, Any],
    recent: list[evidence.PolicyEvent],
    whole_period: list[evidence.PolicyEvent],
) -> str:
    """The one message the LLM gets: the facts as JSON, then the two lists of decisions."""
    month = month_in_words(fact_sheet["briefing_month"])
    return "\n".join(
        [
            f"Write the briefing for {month}. Today is {fact_sheet['today']}.",
            "",
            "# 1. Facts",
            "",
            "```json",
            json.dumps(fact_sheet, indent=1),
            "```",
            "",
            f"# 2. Policy decisions of the latest months ({len(recent)})",
            "",
            event_lines(recent),
            "",
            f"# 3. All policy decisions since {fact_sheet['start']} ({len(whole_period)})",
            "",
            event_lines(whole_period),
        ]
    )


def downloaded_month(raw: Path) -> "pd.Period":
    """The month the oldest file in data/raw/ was downloaded in.

    It is the first month the data may hold only in part: a month-end value
    read before the month ended is not a month-end value. facts.facts() leaves
    it and later months out.
    """
    times = [path.stat().st_mtime for path in raw.iterdir() if path.is_file()]
    return pd.Period(dt.datetime.fromtimestamp(min(times)), freq="M")


def find_claude(environ: dict[str, str] | None = None) -> Path:
    """The Claude Code program: the path in CLAUDE_BIN, else `claude` on the PATH."""
    environ = dict(os.environ) if environ is None else environ
    if environ.get("CLAUDE_BIN"):
        return Path(environ["CLAUDE_BIN"])
    found = shutil.which("claude", path=environ.get("PATH"))
    if found is None:
        raise RuntimeError(
            "Claude Code was not found. Install it, or set CLAUDE_BIN to the program's path."
        )
    return Path(found)


def claude_command(claude: Path, model: str, system: str) -> list[str]:
    """The command line for one briefing. The message is sent on standard input.

    - --system-prompt replaces Claude Code's own system prompt with ours;
    - --tools "" gives it no tools, so it can only write;
    - --setting-sources "" loads no settings, so no hooks and no permissions;
    - --strict-mcp-config with no MCP file connects no MCP servers;
    - --no-session-persistence saves nothing to resume;
    - --output-format json gives the text with the model and the cost.
    """
    return [
        str(claude),
        "--print",
        "--model",
        model,
        "--system-prompt",
        system,
        "--tools",
        "",
        "--setting-sources",
        "",
        "--strict-mcp-config",
        "--disable-slash-commands",
        "--no-session-persistence",
        "--output-format",
        "json",
    ]


def outside_session(environ: dict[str, str] | None = None) -> dict[str, str]:
    """The environment variables for the run: this process's, minus a Claude Code session's."""
    environ = dict(os.environ) if environ is None else environ
    return {name: value for name, value in environ.items() if not SESSION_VARIABLES.match(name)}


def parse_reply(stdout: str, returncode: int, stderr: str) -> Written:
    """The briefing from Claude Code's JSON reply; an error if the run failed.

    The reply's "result" is the text, "total_cost_usd" the cost, and the keys
    of "modelUsage" the models that answered.
    """
    try:
        reply = json.loads(stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            f"Claude Code did not answer with JSON (exit code {returncode}): {stderr[-500:]}"
        ) from error
    if returncode != 0 or reply.get("is_error") or not reply.get("result"):
        raise RuntimeError(f"Claude Code failed (exit code {returncode}): {stdout[-500:]}")
    models = list(reply.get("modelUsage") or {}) or ["not reported"]
    cost = reply.get("total_cost_usd")
    return Written(
        text=str(reply["result"]),
        model=", ".join(models),
        cost_usd=float(cost) if cost is not None else None,
    )


def claude_code(model: str = MODEL, timeout_seconds: int = 600) -> Writer:
    """A Writer that runs the installed Claude Code program, once per briefing.

    It runs in an empty temporary folder, so Claude Code finds no CLAUDE.md
    and no project memory to add to the prompt. Claude Code still adds a short
    block of its own (date, system, folder, account), seen in a test on
    2026-12-06 (decision 0043).
    """

    def write(system: str, message: str) -> Written:
        command = claude_command(find_claude(), model, system)
        with tempfile.TemporaryDirectory() as empty:
            done = subprocess.run(
                command,
                input=message,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=empty,
                env=outside_session(),
                timeout=timeout_seconds,
                check=False,
            )
        return parse_reply(done.stdout, done.returncode, done.stderr)

    return write


def section_text(text: str, heading: str) -> str:
    """The text under a heading, up to the next heading of level 1 or 2; empty if it is missing."""
    found = re.search(
        rf"^{re.escape(heading)}\s*$(.*?)(?=^#{{1,2}} |\Z)", text, re.MULTILINE | re.DOTALL
    )
    return found.group(1) if found else ""


def check(
    text: str, fact_sheet: dict[str, Any], whole_period: list[evidence.PolicyEvent]
) -> list[str]:
    """The faults in a briefing that a program can find; an empty list if there are none.

    It checks the form, not the content: that every heading is there in order,
    that the closing note is there, that the predicted month is named, that the
    length is reasonable, and that every cited decision is in the evidence. The
    predicted month is looked for in the model's section only, because it is
    often the briefing month too, which the title names.
    Whether a cited decision supports its claim, and whether each number matches
    the facts, is not checked (decision 0041).
    """
    problems = []
    position = 0
    for heading in headings(fact_sheet):
        found = re.search(rf"^{re.escape(heading)}\s*$", text[position:], re.MULTILINE)
        if found is None:
            problems.append(f"missing or out of order: {heading!r}")
        else:
            position += found.end()
    if NOT_ADVICE not in text:
        problems.append("the closing note is missing")
    predicted = fact_sheet["prediction"]["predicts"]
    section = section_text(text, "## What the model expects")
    if predicted not in section and month_in_words(predicted) not in section:
        problems.append(
            f"the predicted month ({month_in_words(predicted)}) is not named in the model's section"
        )
    words = len(text.split())
    if not WORDS[0] <= words <= WORDS[1]:
        problems.append(f"{words} words, outside {WORDS[0]} to {WORDS[1]}")
    known = {(event.bank, str(event.day)) for event in whole_period}
    for bank, day in CITATION.findall(text):
        if (bank, day) not in known:
            problems.append(f"cites a decision that is not in the evidence: ({bank}, {day})")
    return problems


def save(
    folder: Path,
    message: str,
    fact_sheet: dict[str, Any],
    written: Written | None,
    problems: list[str],
) -> Path:
    """Write the message, the facts, the briefing (if any) and a record of the run to `folder`."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "message.md").write_text(message, encoding="utf-8")
    (folder / "facts.json").write_text(json.dumps(fact_sheet, indent=1) + "\n", encoding="utf-8")
    record: dict[str, Any] = {
        "briefing_month": fact_sheet["briefing_month"],
        "made_on": fact_sheet["today"],
        "prompt_version": PROMPT_VERSION,
    }
    if written is not None:
        (folder / "briefing.md").write_text(written.text.strip() + "\n", encoding="utf-8")
        record.update(model=written.model, cost_usd=written.cost_usd, problems=problems)
    (folder / "run.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    return folder


def make_briefing(
    fact_sheet: dict[str, Any],
    events: list[evidence.PolicyEvent],
    writer: Writer | None,
    out: Path = BRIEFINGS,
    now: dt.datetime | None = None,
) -> tuple[Path, list[str]]:
    """Write one briefing from the facts and the events and save it; return its folder and problems.

    With writer None (a dry run), only the message and the facts are saved.
    """
    now = dt.datetime.now() if now is None else now
    recent, whole_period = evidence_periods(fact_sheet, events)
    message = user_message(fact_sheet, recent, whole_period)
    folder = out / f"{fact_sheet['briefing_month']}_{now:%Y%m%d-%H%M%S}"
    if writer is None:
        return save(folder, message, fact_sheet, None, []), []
    written = writer(system_prompt(), message)
    problems = check(written.text, fact_sheet, whole_period)
    return save(folder, message, fact_sheet, written, problems), problems


def main() -> None:
    parser = argparse.ArgumentParser(description="Write the briefing (decision 0043).")
    parser.add_argument(
        "--dry-run", action="store_true", help="save only what the LLM would be given"
    )
    arguments = parser.parse_args()
    returns, money, _ = dataset.load()
    fact_sheet = facts.facts(
        returns, money, dt.date.today(), finished_before=downloaded_month(sources.RAW)
    )
    events = evidence.policy_events()
    writer = None if arguments.dry_run else claude_code()
    folder, problems = make_briefing(fact_sheet, events, writer)
    print(f"Saved in {folder}")
    if not arguments.dry_run:
        print("Checks: " + ("passed" if not problems else "; ".join(problems)))


if __name__ == "__main__":
    main()
