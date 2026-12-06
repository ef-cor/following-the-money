"""Tests for experiment E003's code (following_money/pretrained.py and run_e003.py).

They use stand-in forecasters on made-up data, so they need neither torch nor
the network. The most important ones check the timing: a "last value" stand-in
must reproduce E001's momentum exactly, and nothing that was not yet known at a
decision month may change its forecast.
"""

import numpy as np
import pandas as pd
import pytest

from following_money import dataset, model, pretrained, run_e003


def months(first: str, count: int) -> "pd.PeriodIndex":
    return pd.period_range(first, periods=count, freq="M")


def made_up_data(count: int = 120) -> tuple["pd.DataFrame", "pd.DataFrame"]:
    """Random monthly returns and liquidity from 2005, with Bitcoin joining in 2015."""
    rng = np.random.default_rng(3)
    index = months("2005-01", count)
    returns = pd.DataFrame(
        rng.normal(0.005, 0.04, size=(count, len(dataset.ASSETS))),
        index=index,
        columns=dataset.ASSETS,
    )
    returns.loc[: pd.Period("2014-12", freq="M"), "bitcoin"] = np.nan
    money = pd.DataFrame(
        {
            "total": np.exp(np.cumsum(rng.normal(0.01, 0.02, count))),
            "fed_share": 0.4 + np.cumsum(rng.normal(0, 0.005, count)),
            "m2": np.exp(np.cumsum(rng.normal(0.005, 0.005, count))),
            "fed_funds": np.abs(np.cumsum(rng.normal(0, 0.2, count))),
        },
        index=index,
    )
    return returns, money


def decisions(*dated: str) -> dict["pd.Period", list[str]]:
    """Every class but Bitcoin, at each of the given decision months."""
    classes = [a for a in dataset.ASSETS if a != "bitcoin"]
    return {pd.Period(d, freq="M"): classes for d in dated}


def test_a_last_value_forecaster_gives_exactly_e001s_momentum() -> None:
    returns, money = made_up_data()
    chosen = decisions("2012-06", "2013-01", "2014-03")
    forecasts = pretrained.walk_forward_pretrained(
        returns, money, chosen, pretrained.last_value, with_liquidity=False
    )
    momentum = model.momentum(returns).loc[forecasts.index, forecasts.columns]
    pd.testing.assert_frame_equal(
        forecasts.dropna(axis=1), momentum[forecasts.dropna(axis=1).columns], check_freq=False
    )


def everything_mean(table: "pd.DataFrame") -> "pd.DataFrame":
    """A stand-in that reads every column it is given, covariates included."""
    numbers = table.drop(columns=["timestamp"]).groupby("item_id").mean().sum(axis=1)
    return pd.DataFrame({step: numbers for step in range(1, pretrained.HORIZON + 1)})


def test_nothing_unknown_at_the_decision_month_changes_its_forecast() -> None:
    returns, money = made_up_data()
    decision = pd.Period("2012-06", freq="M")
    chosen = decisions(str(decision))
    before = pretrained.walk_forward_pretrained(
        returns, money, chosen, everything_mean, with_liquidity=True
    )
    # Change everything not yet known at the end of June 2012: every return after
    # June (after April for real estate), and liquidity after May.
    changed_returns, changed_money = returns.copy(), money.copy()
    changed_returns.loc[changed_returns.index > decision] = 0.9
    changed_returns.loc[changed_returns.index > decision - 2, "real_estate"] = 0.9
    changed_money.loc[changed_money.index > decision - 1] = 99.0
    after = pretrained.walk_forward_pretrained(
        changed_returns, changed_money, chosen, everything_mean, with_liquidity=True
    )
    pd.testing.assert_frame_equal(before, after)

    # And the stand-in does read the covariates: liquidity known by then changes it.
    changed_money.loc[changed_money.index == decision - 1] = 99.0
    moved = pretrained.walk_forward_pretrained(
        changed_returns, changed_money, chosen, everything_mean, with_liquidity=True
    )
    assert not before.equals(moved)


def test_the_step_read_lands_on_the_month_after_the_decision() -> None:
    returns, money = made_up_data()

    def step_number(table: "pd.DataFrame") -> "pd.DataFrame":
        items = table["item_id"].unique()
        return pd.DataFrame(
            {s: [float(s)] * len(items) for s in range(1, pretrained.HORIZON + 1)}, index=items
        )

    forecasts = pretrained.walk_forward_pretrained(
        returns, money, decisions("2012-06"), step_number, with_liquidity=False
    )
    row = forecasts.iloc[0]
    assert row["real_estate"] == 3.0
    assert row["equities"] == row["gold"] == 1.0


def test_a_context_starts_in_2007_and_ends_at_the_last_known_month() -> None:
    returns, money = made_up_data()
    table = pretrained.contexts(returns, money, decisions("2012-06"), with_liquidity=True)
    gold = table[table["item_id"] == "gold|2012-06"]
    house = table[table["item_id"] == "real_estate|2012-06"]
    assert str(gold["timestamp"].min().date()) == "2007-01-01"
    assert str(gold["timestamp"].max().date()) == "2012-06-01"
    assert str(house["timestamp"].max().date()) == "2012-04-01"


def test_the_liquidity_covariates_are_one_month_old() -> None:
    returns, money = made_up_data()
    table = pretrained.contexts(returns, money, decisions("2012-06"), with_liquidity=True)
    last = table[table["item_id"] == "gold|2012-06"].iloc[-1]
    # June's covariates hold the change of the liquidity total from February to May:
    # the figures known at the end of June are one month old.
    total = money["total"].reindex(pd.PeriodIndex(["2012-02", "2012-05"], freq="M"))
    february, may = total.to_numpy(dtype=float)
    assert last["liquidity_3"] == pytest.approx(np.log(may / february))


def test_the_decisions_are_the_months_and_classes_the_ridge_predicts() -> None:
    ridge = pd.DataFrame(np.nan, index=months("2013-02", 2), columns=dataset.ASSETS)
    ridge.loc[pd.Period("2013-02", freq="M"), ["gold", "bonds"]] = 0.1
    ridge.loc[pd.Period("2013-03", freq="M"), "equities"] = 0.1
    assert pretrained.decisions_of(ridge) == {
        pd.Period("2013-02", freq="M"): ["bonds", "gold"],
        pd.Period("2013-03", freq="M"): ["equities"],
    }


def test_restrict_keeps_only_the_ridges_cells_and_subtracts_their_mean() -> None:
    ridge = pd.DataFrame({"gold": [0.1, np.nan], "bonds": [0.2, 0.3]}, index=months("2013-02", 2))
    forecasts = pd.DataFrame(
        {"gold": [1.0, 5.0], "bonds": [3.0, 7.0]}, index=months("2013-01", 3)[1:]
    )
    restricted = run_e003.restrict(forecasts, ridge)
    assert restricted.iloc[0].tolist() == [-1.0, 1.0]
    assert np.isnan(restricted.iloc[1]["gold"]) and restricted.iloc[1]["bonds"] == 0.0


def test_identical_rankings_have_a_similarity_of_one() -> None:
    a = pd.DataFrame({"gold": [1.0, 2.0], "bonds": [2.0, 1.0], "equities": [3.0, 0.0]})
    assert run_e003.ranking_similarity(a, a * 10, a.index) == pytest.approx(1.0)
    assert run_e003.ranking_similarity(a, -a, a.index) == pytest.approx(-1.0)


def test_similarity_skips_months_outside_the_rows_and_months_without_a_ranking() -> None:
    a = pd.DataFrame({"gold": [1.0, 1.0, 5.0], "bonds": [2.0, 1.0, 1.0]})
    b = pd.DataFrame({"gold": [1.0, 2.0, 1.0], "bonds": [2.0, 1.0, 5.0]})
    # Row 1 of a puts both classes level (no rank correlation); row 2 is not asked for.
    assert run_e003.ranking_similarity(a, b, pd.Index([0, 1])) == pytest.approx(1.0)


def test_a_method_scored_on_other_cells_stops_the_run() -> None:
    index = months("2013-03", 2)
    ridge = pd.DataFrame({"hit": [1, 0], "ic": [0.1, 0.2], "classes": [5, 5]}, index=index)
    other = ridge.assign(classes=[5, 4])
    run_e003.check_same_cells({"ridge": ridge, "same": ridge.copy()})
    with pytest.raises(RuntimeError, match="other"):
        run_e003.check_same_cells({"ridge": ridge, "other": other})


def test_a_paired_difference_is_also_counted_by_calendar_year() -> None:
    index = months("2013-01", 24)
    a = pd.DataFrame({"ic": [0.2] * 24}, index=index)
    b = pd.DataFrame({"ic": [0.1] * 12 + [0.3] * 12}, index=index)
    years = run_e003.paired(a, b)["by_calendar_year"]
    assert (years["years"], years["positive"]) == (2, 1)


def test_the_real_models_steps_are_checked_against_its_contexts() -> None:
    table = pd.DataFrame(
        {"item_id": ["x", "x"], "timestamp": pd.to_datetime(["2012-05-01", "2012-06-01"])}
    )
    good = pd.DataFrame(
        {
            "item_id": ["x"] * 3,
            "timestamp": pd.to_datetime(["2012-07-01", "2012-08-01", "2012-09-01"]),
            "step": [1, 2, 3],
        }
    )
    pretrained.check_steps(table, good)
    with pytest.raises(RuntimeError, match="do not follow"):
        pretrained.check_steps(
            table, good.assign(timestamp=good["timestamp"] + pd.DateOffset(months=1))
        )


def test_e003_refuses_refresh(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["run_e003", "--refresh"])
    with pytest.raises(SystemExit):
        run_e003.main()


def test_the_training_cutoff_leaves_twenty_of_e001s_months_outside_it() -> None:
    scored = months("2013-03", 163)
    assert int((scored > pretrained.TRAINING_CUTOFF).sum()) == 20
