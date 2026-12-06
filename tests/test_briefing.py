"""Tests for the briefing writer: its facts, its evidence, its message and its checks.

None of these tests uses the internet, the downloaded data or Claude: the
writer is a stand-in, and the data is made up. The committed results/ files
are read, as the briefing reads them, for the model's prediction and record.
"""

import datetime as dt
import itertools
import json
import os
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from following_money import briefing, dataset, evidence, facts


def months(first: str, count: int) -> "pd.PeriodIndex":
    return pd.period_range(first, periods=count, freq="M")


def days(values: dict[str, float]) -> "pd.Series[float]":
    """A daily rate series from {"YYYY-MM-DD": value}; NaN marks a day without a value."""
    return pd.Series(list(values.values()), index=pd.DatetimeIndex(list(values)))


# ---------- the evidence ----------


def test_a_rate_change_is_an_event_and_a_day_without_a_value_is_not() -> None:
    rates = days({"2022-03-15": 0.25, "2022-03-16": np.nan, "2022-03-17": 0.50, "2022-03-18": 0.50})
    events = evidence.rate_changes(rates, "Fed", "target", "X")
    assert [(e.day, e.before, e.after) for e in events] == [(dt.date(2022, 3, 17), 0.25, 0.50)]
    assert events[0].describe() == ("2022-03-17 Fed raised its target from 0.25% to 0.50% (FRED X)")


def test_a_fall_is_described_as_a_cut() -> None:
    events = evidence.rate_changes(days({"2020-03-02": 1.75, "2020-03-03": 1.25}), "Fed", "t", "X")
    assert " cut its t from 1.75% to 1.25%" in events[0].describe()


def test_the_feds_two_series_join_on_the_day_the_target_range_began() -> None:
    single = days({"2008-10-28": 1.50, "2008-10-29": 1.00, "2008-12-15": 1.00, "2008-12-16": 1.00})
    upper = days({"2008-12-15": 9.99, "2008-12-16": 0.25, "2008-12-17": 0.25})
    events = evidence.fed_events(single, upper)
    assert [(str(e.day), e.after, e.series) for e in events] == [
        ("2008-10-29", 1.00, "DFEDTAR"),
        ("2008-12-16", 0.25, "DFEDTARU"),
    ]
    assert events[1].rate == "federal funds target range (upper limit)"


def test_retrieval_keeps_the_events_between_two_days_both_included() -> None:
    events = evidence.rate_changes(
        days({"2025-01-01": 1.0, "2025-02-01": 2.0, "2025-03-01": 3.0, "2025-04-01": 4.0}),
        "ECB",
        "rate",
        "X",
    )
    picked = evidence.between(events, dt.date(2025, 2, 1), dt.date(2025, 3, 1))
    assert [e.after for e in picked] == [2.0, 3.0]


def test_a_change_across_a_long_gap_in_the_series_is_not_an_event() -> None:
    rates = days({"2000-06-01": 4.25, "2008-10-15": 3.75, "2008-11-12": 3.25})
    events = evidence.rate_changes(rates, "ECB", "main rate", "X")
    assert [(str(e.day), e.before) for e in events] == [("2008-11-12", 3.75)]


def test_a_change_undone_within_a_week_is_marked_on_both_days() -> None:
    rates = days(
        {
            "2008-10-07": 3.25,
            "2008-10-08": 2.75,
            "2008-10-09": 3.25,
            "2008-11-11": 3.25,
            "2008-11-12": 2.75,
        }
    )
    events = evidence.mark_reversals(evidence.rate_changes(rates, "ECB", "deposit rate", "X"))
    assert [bool(e.note) for e in events] == [True, True, False]
    assert events[0].describe().endswith("(FRED X; undone within 7 days)")


# ---------- the facts ----------


def test_growth_starts_at_100_the_month_before_the_start_and_compounds() -> None:
    returns = pd.Series([0.5, 0.1, -0.5], index=months("2007-12", 3))
    index = facts.index_from_returns(returns, pd.Period("2008-01", freq="M"))
    assert [str(m) for m in index.index] == ["2007-12", "2008-01", "2008-02"]
    assert list(index) == pytest.approx([100, 110, 55])


def test_a_class_that_starts_late_is_indexed_from_its_own_first_month() -> None:
    returns = pd.Series([np.nan, np.nan, 1.0], index=months("2008-01", 3))
    index = facts.index_from_returns(returns, pd.Period("2008-01", freq="M"))
    assert str(index.index[0]) == "2008-02"
    assert list(index) == pytest.approx([100, 200])


def test_a_class_that_grew_as_fast_as_m2_has_a_ratio_of_100() -> None:
    m2 = pd.Series([50.0, 100, 200, 400], index=months("2007-11", 4))
    asset = pd.Series([100.0, 200, 400], index=months("2007-12", 3))
    ratio = facts.against_money(asset, m2)
    assert ratio["m2_index"] == 400.0
    assert ratio["ratio_index"] == 100.0


def test_the_ratio_is_taken_at_the_latest_month_m2_has() -> None:
    m2 = pd.Series([100.0, 110], index=months("2007-12", 2))
    asset = pd.Series([100.0, 120, 999], index=months("2007-12", 3))
    assert facts.against_money(asset, m2)["month"] == "2008-01"


def test_a_year_is_compounded_and_a_part_year_says_how_many_months_it_has() -> None:
    returns = pd.Series([0.1] * 12 + [0.5], index=months("2008-01", 13))
    years = facts.by_year(returns, pd.Period("2008-01", freq="M"))
    assert years["2008"] == {"return": facts.percent(1.1**12 - 1), "months": 12}
    assert years["2009"] == {"return": 50.0, "months": 1}


def made_up_data() -> tuple["pd.DataFrame", "pd.DataFrame"]:
    """Thirty months of small returns for every class, with equities ending a month early."""
    index = months("2007-01", 30)
    returns = pd.DataFrame(0.01, index=index, columns=dataset.ASSETS)
    returns.loc[index[-1], "equities"] = np.nan
    one = pd.Series(1.0, index=index)
    money = dataset.liquidity(
        fed_millions_usd=one * 1_000_000,
        ecb_millions_eur=one * 1_000_000,
        boj_100_millions_yen=one * 1_000_000,
        usd_per_eur=one,
        yen_per_usd=one * 100,
        m2_billions_usd=one * 1000 * np.arange(1, 31),
        fed_funds_percent=one,
    )
    return returns, money


def test_the_briefing_month_is_the_latest_month_any_class_has() -> None:
    returns, money = made_up_data()
    sheet = facts.facts(returns, money, dt.date(2026, 12, 6))
    assert sheet["briefing_month"] == "2009-06"
    assert sheet["past_12_months"]["equities"]["to"] == "2009-05"
    assert sheet["liquidity"]["per_bank"]["Federal Reserve"]["billions_usd"] == 1000


def test_the_rows_from_the_download_month_on_are_left_out() -> None:
    returns, money = made_up_data()
    sheet = facts.facts(
        returns, money, dt.date(2026, 12, 6), finished_before=pd.Period("2009-06", freq="M")
    )
    assert sheet["briefing_month"] == "2009-05"
    assert sheet["liquidity"]["three_central_banks_total"]["month"] == "2009-05"


def test_balance_sheets_by_year_separate_the_exchange_rate_and_mark_a_part_year() -> None:
    index = months("2007-12", 14)
    one = pd.Series(1.0, index=index)
    # The Bank of Japan holds the same yen all along, but the yen halves in value in 2008.
    yen_per_usd = pd.Series([100.0] * 12 + [200.0] * 2, index=index)
    money = dataset.liquidity(
        fed_millions_usd=one * 1000,
        ecb_millions_eur=one * 1000,
        boj_100_millions_yen=one * 100_000,  # 10,000 billion yen: 100, then 50 billion dollars
        usd_per_eur=one,
        yen_per_usd=yen_per_usd,
        m2_billions_usd=one,
        fed_funds_percent=one,
    )
    years = facts.balance_sheets_by_year(money, pd.Period("2008-01", freq="M"))
    assert years["2008"]["Bank of Japan"] == {
        "change_billions_usd": -50,
        "change_own_currency_percent": 0.0,
    }
    assert (years["2008"]["months"], years["2009"]["months"]) == (12, 1)
    assert years["2009"]["to"] == "2009-01"


def test_a_prediction_for_a_month_that_is_over_says_so_with_what_is_known_of_it() -> None:
    returns, _ = made_up_data()
    over = facts.prediction_facts(facts.RESULTS, dt.date(2099, 1, 1), returns)
    assert over["predicted_month_is_over"] is True
    early = facts.prediction_facts(facts.RESULTS, dt.date(2000, 1, 1), returns)
    assert early["predicted_month_is_over"] is False


def test_the_outcome_names_the_classes_without_data_for_the_predicted_month() -> None:
    predicts = pd.Period(
        json.loads((facts.RESULTS / "latest_prediction.json").read_text(encoding="utf-8"))[
            "predicts"
        ],
        freq="M",
    )
    returns = pd.DataFrame(0.02, index=pd.PeriodIndex([predicts]), columns=dataset.ASSETS)
    returns.loc[predicts, "equities"] = np.nan
    outcome = facts.prediction_facts(facts.RESULTS, dt.date(2099, 1, 1), returns)["outcome_so_far"]
    assert outcome["classes_without_data_yet"] == ["equities"]
    assert outcome["can_be_scored"] is False
    assert outcome["returns_in_the_predicted_month_percent"]["gold"] == 2.0


def test_the_model_record_carries_e001s_recorded_verdicts() -> None:
    record = facts.model_record(facts.RESULTS)
    assert record["verdicts"] == {
        "does the model predict next month's best class": "inconclusive",
        "does liquidity add to the prediction": "not supported",
    }
    assert record["simple_rule_did_as_well_or_better_on_both_measures"] is True
    assert record["hit_rate_standard_error_points"] == 3.5


def test_the_model_record_is_refused_when_the_results_no_longer_match_e001(
    tmp_path: Path,
) -> None:
    summary = json.loads((facts.RESULTS / "e001_summary.json").read_text(encoding="utf-8"))
    summary["scored_months"] = "2013-03 to 2026-12"
    (tmp_path / "e001_summary.json").write_text(json.dumps(summary), encoding="utf-8")
    with pytest.raises(ValueError, match="no longer match the recorded E001"):
        facts.model_record(tmp_path)


# ---------- the message and the call ----------


def sheet(**changes: Any) -> dict[str, Any]:
    """The few facts the message and the checks read, with any of them changed."""
    base: dict[str, Any] = {
        "today": "2026-12-06",
        "briefing_month": "2026-11",
        "start": "2008-01",
        "prediction": {"predicts": "2026-11"},
    }
    return base | changes


def events_on(*dated: str) -> list[evidence.PolicyEvent]:
    return [
        evidence.PolicyEvent(dt.date.fromisoformat(d), "Fed", "target", 1.0, 2.0, "X")
        for d in dated
    ]


def test_the_latest_months_start_two_months_before_the_briefing_month_and_run_to_today() -> None:
    events = events_on("2007-12-31", "2008-01-01", "2026-08-31", "2026-09-01", "2026-12-06")
    recent, whole = briefing.evidence_periods(sheet(), events)
    assert [str(e.day) for e in recent] == ["2026-09-01", "2026-12-06"]
    assert [str(e.day) for e in whole] == ["2008-01-01", "2026-08-31", "2026-09-01", "2026-12-06"]


def test_the_message_holds_the_facts_and_both_lists_of_decisions() -> None:
    message = briefing.user_message(sheet(), [], events_on("2022-03-17"))
    assert "Write the briefing for November 2026. Today is 2026-12-06." in message
    assert '"briefing_month": "2026-11"' in message
    assert "latest months (0)\n\n- none" in message
    assert "- 2022-03-17 Fed raised its target from 1.00% to 2.00% (FRED X)" in message


def test_the_call_gives_claude_our_prompt_and_nothing_else() -> None:
    command = briefing.claude_command(Path("claude"), "claude-opus-5-5", "SYSTEM")
    pairs = dict(itertools.pairwise(command))
    assert pairs["--system-prompt"] == "SYSTEM"
    assert pairs["--tools"] == ""
    assert pairs["--setting-sources"] == ""
    assert pairs["--model"] == "claude-opus-5-5"
    assert "--strict-mcp-config" in command and "--print" in command


def test_the_call_does_not_run_as_part_of_a_claude_code_session() -> None:
    environment = briefing.outside_session({"CLAUDECODE": "1", "CLAUDE_CODE_X": "y", "PATH": "p"})
    assert environment == {"PATH": "p"}


def test_the_download_month_is_the_month_of_the_oldest_file(tmp_path: Path) -> None:
    for name, day in [
        ("a.csv", dt.datetime(2026, 11, 30, 12)),
        ("b.csv", dt.datetime(2026, 12, 5)),
    ]:
        (tmp_path / name).write_text("x")
        os.utime(tmp_path / name, (day.timestamp(), day.timestamp()))
    assert briefing.downloaded_month(tmp_path) == pd.Period("2026-11", freq="M")


def test_claude_bin_names_the_program_and_a_missing_program_is_an_error() -> None:
    assert briefing.find_claude({"CLAUDE_BIN": "C:/x/claude.exe"}) == Path("C:/x/claude.exe")
    with pytest.raises(RuntimeError, match="not found"):
        briefing.find_claude({"PATH": ""})


def test_the_reply_gives_the_text_the_model_and_the_cost() -> None:
    reply = {"result": "Text", "is_error": False, "total_cost_usd": 0.2, "modelUsage": {"m": {}}}
    written = briefing.parse_reply(json.dumps(reply), 0, "")
    assert written == briefing.Written("Text", "m", 0.2)


@pytest.mark.parametrize(
    ("stdout", "returncode"),
    [("not json", 1), (json.dumps({"is_error": True, "result": "x"}), 0), ('{"result": ""}', 0)],
)
def test_a_failed_run_is_an_error(stdout: str, returncode: int) -> None:
    with pytest.raises(RuntimeError, match="Claude Code"):
        briefing.parse_reply(stdout, returncode, "")


# ---------- the checks ----------


def good_text(**replace: str) -> str:
    """A briefing that passes every check; `replace` swaps a piece of it for another."""
    parts = {
        "title": "# Briefing: November 2026",
        "latest": "## The latest month",
        "since": "## Since 2008",
        "model": "## What the model expects",
        "gaps": "## What the evidence does not show",
        "body": "The Fed raised its rate (Fed, 2022-03-17). " + "word " * 400,
        "forecast": "The model forecast November 2026.",
        "note": briefing.NOT_ADVICE,
    }
    parts |= replace
    order = ["title", "body", "latest", "since", "model", "forecast", "gaps", "note"]
    return "\n\n".join(parts[key] for key in order)


def test_a_good_briefing_has_no_problems() -> None:
    assert briefing.check(good_text(), sheet(), events_on("2022-03-17")) == []


@pytest.mark.parametrize(
    ("replace", "problem"),
    [
        ({"since": "## Since 2010"}, "missing or out of order: '## Since 2008'"),
        ({"note": ""}, "the closing note is missing"),
        (
            {"forecast": "The model forecast a month."},
            "the predicted month (November 2026) is not named in the model's section",
        ),
        ({"body": "Short."}, "words, outside 300 to 1000"),
        (
            {"body": "Rates rose (ECB, 2022-03-17). " + "word " * 400},
            "cites a decision that is not in the evidence: (ECB, 2022-03-17)",
        ),
        (
            {"body": "Rates rose (Fed, 2022-03-17; ECB, 2022-07-27). " + "word " * 400},
            "cites a decision that is not in the evidence: (ECB, 2022-07-27)",
        ),
    ],
)
def test_each_fault_is_found(replace: dict[str, str], problem: str) -> None:
    problems = briefing.check(good_text(**replace), sheet(), events_on("2022-03-17"))
    assert any(problem in found for found in problems), problems


def test_headings_out_of_order_are_found() -> None:
    swapped = good_text(
        model="## What the evidence does not show", gaps="## What the model expects"
    )
    problems = briefing.check(swapped, sheet(), events_on("2022-03-17"))
    assert problems[0] == "missing or out of order: '## What the evidence does not show'"


def test_the_prompt_asks_for_what_the_checks_look_for() -> None:
    prompt = briefing.system_prompt()
    for heading in ["## The latest month", "## What the model expects", "## Since <the year"]:
        assert heading in prompt
    assert "## What the evidence does not show" in prompt
    assert briefing.NOT_ADVICE in prompt
    assert "(Fed, YYYY-MM-DD)" in prompt


# ---------- a whole run ----------


def test_a_briefing_is_saved_with_its_message_facts_and_record(tmp_path: Path) -> None:
    seen: list[str] = []

    def stand_in(system: str, message: str) -> briefing.Written:
        seen.append(system)
        return briefing.Written(good_text(), "stand-in", None)

    folder, problems = briefing.make_briefing(
        sheet(), events_on("2022-03-17"), stand_in, tmp_path, dt.datetime(2026, 12, 6, 21, 30)
    )
    assert folder.name == "2026-11_20261206-213000"
    assert problems == []
    assert seen == [briefing.system_prompt()]
    record = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    assert record["prompt_version"] == briefing.PROMPT_VERSION
    assert record["model"] == "stand-in"
    assert (folder / "briefing.md").read_text(encoding="utf-8").startswith("# Briefing")
    assert "2022-03-17" in (folder / "message.md").read_text(encoding="utf-8")


def test_a_dry_run_saves_the_message_but_no_briefing(tmp_path: Path) -> None:
    folder, _ = briefing.make_briefing(sheet(), [], None, tmp_path)
    assert (folder / "message.md").exists()
    assert not (folder / "briefing.md").exists()
