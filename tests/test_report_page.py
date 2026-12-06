"""Tests for following_money/report_page.py, the page that reports E001 to business readers.

The page re-presents E001; it computes no new result. These tests pin its
figures to the reviewed entry in knowledge/experiments.md, so a page that
disagreed with the log would fail here. They read the committed results/, and
are meant to fail after E001 is run again on newer data: a new run is a new
experiment entry, and the page must not change quietly (check_recorded).
"""

import copy
import re
import shutil
from pathlib import Path

import pytest

from following_money import report_page

RESULTS = report_page.RESULTS


@pytest.fixture(scope="module")
def results() -> report_page.Results:
    return report_page.load(RESULTS)


@pytest.fixture(scope="module")
def text(results: report_page.Results) -> str:
    """The page with its tags removed and its spaces collapsed, as a reader sees it."""
    plain = re.sub(r"<[^>]+>", " ", report_page.page(results))
    return " ".join(plain.split())


def test_the_verdicts_follow_the_rules_written_before_the_run(
    results: report_page.Results,
) -> None:
    assert report_page.verdicts(results.summary) == {"a": "inconclusive", "b": "not supported"}
    clear = copy.deepcopy(results.summary)
    clear["methods"]["full"].update(ic_t=2.5, hit_rate=0.40)
    clear["liquidity_adds"].update(t=2.1)
    assert report_page.verdicts(clear) == {"a": "supported", "b": "supported"}
    weak = copy.deepcopy(results.summary)
    weak["methods"]["full"].update(ic_t=0.5)
    assert report_page.verdicts(weak)["a"] == "not supported"


def test_a_changed_result_refuses_to_build_the_page(results: report_page.Results) -> None:
    changed = copy.deepcopy(results.summary)
    changed["methods"]["full"]["ic_t"] = 2.5
    changed["methods"]["full"]["hit_rate"] = 0.40
    with pytest.raises(ValueError, match="new experiment entry"):
        report_page.page(report_page.Results(changed, results.scores, results.prediction))


def test_the_periods_match_the_experiment_log(results: report_page.Results) -> None:
    before, after = report_page.periods(results.scores)
    # knowledge/experiments.md, E001, the split at 2019-03.
    assert (before["first"], before["months"], before["classes"]) == ("2013-03", 72, 5)
    assert (after["first"], after["months"], after["classes"]) == ("2019-03", 91, 6)
    assert round(before["chance"], 3) == 0.200 and round(after["chance"], 3) == 0.167
    assert round(before["full"]["hit_rate"], 3) == 0.181
    assert round(before["full"]["mean_ic"], 3) == 0.042
    assert round(after["full"]["hit_rate"], 3) == 0.352
    assert round(after["full"]["mean_ic"], 3) == 0.106
    assert round(before["momentum"]["mean_ic"], 3) == 0.175


def test_the_picks_and_the_years_match_the_experiment_log(results: report_page.Results) -> None:
    picks = report_page.picks(results.scores)
    assert picks["bitcoin"] == {"picked": 60, "won": 36}
    assert sum(counts["picked"] for counts in picks.values()) == 91
    years = report_page.yearly_ic(results.scores)
    # Corrected on 2026-12-06: 2022 sums to exactly zero (the E001 entry's correction note).
    assert (len(years), *report_page.positive_years(years)) == (14, 8, ["2022"])
    assert (years.loc["2013", "months"], years.loc["2026", "months"]) == (10, 9)
    momentum = report_page.yearly_ic(results.scores, "momentum")
    assert int((momentum["mean_ic"] > 0).sum()) == 12
    # "Four calendar years (2017, 2020, 2021 and 2025) sum to 14.8 of the total summed IC of 12.6."
    summed = results.scores[("full", "ic")].groupby(lambda month: str(month)[:4]).sum()
    assert round(float(summed[["2017", "2020", "2021", "2025"]].sum()), 1) == 14.8
    assert round(float(summed.sum()), 1) == 12.6


def test_the_page_states_the_recorded_figures(text: str) -> None:
    for figure in (
        "45 of 163",
        "Inconclusive",
        "Not supported",
        "in 46 months against the model's 45",
        "72 months · 5 classes",
        "91 months · 6 classes",
        "Bitcoin as the best class in 60 months",
        "positive in 8 of 14 years, and exactly zero in 2022",
        "2013 (10 months)",
        "picked the winner in 52 months",
        "not returns an investor could have earned",
        "open question 12",
    ):
        assert figure in text, figure


def test_the_verdicts_and_caveats_come_before_the_prediction(text: str) -> None:
    prediction = text.index("Where the model expects money to flow")
    for earlier in (
        "Not investment advice",
        "Inconclusive",
        "Not supported",
        "not returns an investor",
    ):
        assert text.index(earlier) < prediction, earlier


def test_the_page_is_self_contained_and_keeps_its_bars_in_print(
    results: report_page.Results,
) -> None:
    built = report_page.page(results)
    assert "<script" not in built, "no scripts"
    assert not re.search(r"(src|href)=\"https?:", built), "nothing loaded from the internet"
    assert "print-color-adjust: exact" in built


def test_bars_escape_their_labels_and_draw_negative_values_left() -> None:
    drawn = report_page.bars([("<b>", -0.5, "-0.5"), ("ok", 1.0, "1.0")])
    assert "<b>" not in drawn and "&lt;b&gt;" in drawn
    assert "left:25.0%;width:25.0%" in drawn, "a negative half of the scale ends at the centre"
    assert "left:50.0%;width:50.0%" in drawn
    assert 'class="centre"' in drawn


def test_the_committed_page_is_current(tmp_path: Path) -> None:
    """results/e001_report.html must be what the code builds from the committed results."""
    for name in ("e001_summary.json", "e001_scores.csv", "latest_prediction.json"):
        shutil.copy(RESULTS / name, tmp_path / name)
    built = report_page.write(tmp_path).read_text(encoding="utf-8")
    committed = (RESULTS / report_page.PAGE).read_text(encoding="utf-8")
    assert built == committed, "run `uv run python -m following_money.report_page` and commit"
