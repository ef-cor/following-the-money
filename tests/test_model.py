"""Tests for the core model's code (following_money/), on small made-up data.

None of these tests uses the internet or the downloaded data. The most
important one is test_walk_forward_never_uses_later_data: a prediction made at
the end of a month must not change when anything after that month changes.
"""

import math

import numpy as np
import pandas as pd
import pytest

from following_money import dataset, evaluate, model, sources


def months(first: str, count: int) -> "pd.PeriodIndex":
    return pd.period_range(first, periods=count, freq="M")


# ---------- reading the downloads ----------


def test_fred_csv_turns_dots_into_missing_values() -> None:
    text = "observation_date,WALCL\n2008-01-02,900\n2008-01-09,.\n2008-01-16,950\n"
    series = sources.parse_fred_csv(text)
    assert series.name == "WALCL"
    assert list(series.isna()) == [False, True, False]
    assert series.iloc[2] == 950


def test_french_csv_reads_only_the_monthly_rows() -> None:
    text = (
        "Some description\n\n,Mkt-RF,SMB,HML,RF\n"
        "200801   ,-8.00,1.00,0.50,0.20\n200802   ,1.00,-99.99,0.10,0.15\n\n"
        " Annual Factors: January-December\n,Mkt-RF,SMB,HML,RF\n  2008,-40.00,1.0,2.0,1.5\n"
    )
    table = sources.parse_french_csv(text)
    assert list(table.index.astype(str)) == ["2008-01", "2008-02"]
    assert table["Mkt-RF"].iloc[0] == -8.0
    assert math.isnan(table["SMB"].iloc[1])  # -99.99 means missing


def test_world_bank_column_is_found_by_its_name() -> None:
    sheet = pd.DataFrame(
        [
            ["Pink Sheet", None, None],
            [None, "Crude oil", "Gold"],
            [None, "($/bbl)", "($/troy oz)"],
            ["2008M01", 90.0, 890.0],
            ["2008M02", 95.0, "…"],
        ]
    )
    gold = sources.world_bank_column(sheet, "Gold")
    assert list(gold.index.astype(str)) == ["2008-01", "2008-02"]
    assert gold.iloc[0] == 890.0 and math.isnan(gold.iloc[1])


# ---------- building the monthly tables ----------


def test_month_end_takes_the_last_value_of_each_month() -> None:
    days = pd.to_datetime(["2008-01-02", "2008-01-31", "2008-02-15"])
    monthly = dataset.month_end(pd.Series([1.0, 2.0, 3.0], index=days))
    assert list(monthly) == [2.0, 3.0]


def test_bond_return_is_carry_minus_duration_times_the_change_in_yield() -> None:
    yields = pd.Series([4.0, 5.0], index=months("2008-01", 2))
    second = dataset.bond_returns(yields).iloc[1]
    assert second == pytest.approx(0.04 / 12 - dataset.BOND_DURATION * 0.01)


def test_liquidity_converts_every_balance_sheet_to_billions_of_dollars() -> None:
    one = pd.Series([1.0], index=months("2008-01", 1))
    table = dataset.liquidity(
        fed_millions_usd=one * 1000,  # 1 billion dollars
        ecb_millions_eur=one * 1000,  # 1 billion euros, at 2 dollars per euro
        boj_100_millions_yen=one * 1000,  # 100 billion yen, at 100 yen per dollar
        usd_per_eur=one * 2,
        yen_per_usd=one * 100,
        m2_billions_usd=one,
        fed_funds_percent=one,
    )
    assert table["total"].iloc[0] == pytest.approx(1 + 2 + 1)
    assert table["fed_share"].iloc[0] == pytest.approx(0.25)


# ---------- the model ----------


def test_ridge_with_a_tiny_penalty_finds_the_true_line() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(size=(200, 2))
    y = 3.0 + 2.0 * x[:, 0] - 1.0 * x[:, 1]
    fitted = model.fit_ridge(x, y, alpha=1e-9)
    assert model.predict(fitted, np.array([[1.0, 1.0]]))[0] == pytest.approx(4.0)


def test_ridge_with_a_huge_penalty_predicts_the_mean() -> None:
    rng = np.random.default_rng(1)
    x = rng.normal(size=(100, 3))
    y = 5.0 + x[:, 0]
    fitted = model.fit_ridge(x, y, alpha=1e12)
    assert model.predict(fitted, np.array([[3.0, 0.0, 0.0]]))[0] == pytest.approx(
        y.mean(), abs=1e-6
    )


def test_real_estate_trend_uses_the_return_from_two_months_before() -> None:
    index = months("2008-01", 4)
    returns = pd.DataFrame({asset: [0.0] * 4 for asset in dataset.ASSETS}, index=index)
    returns["real_estate"] = [0.01, 0.02, 0.03, 0.04]
    known = model.trend_inputs(returns, "real_estate")["trend_1"]
    assert known.iloc[3] == pytest.approx(np.log1p(0.02))  # at April 2008: February's return


def test_liquidity_inputs_are_one_month_old() -> None:
    index = months("2008-01", 6)
    money = pd.DataFrame(
        {"total": np.arange(1.0, 7.0), "fed_share": 0.5, "m2": 1.0, "fed_funds": np.arange(6.0)},
        index=index,
    )
    table = model.liquidity_inputs(money)
    # At June (row 5) the 3-month change uses May minus February: 4 - 1 = 3 points.
    assert table["fed_funds_3"].iloc[5] == pytest.approx(3.0)


def made_up_data(count: int = 200) -> tuple["pd.DataFrame", "pd.DataFrame"]:
    """Random monthly returns and liquidity from 2005, enough for the test to start."""
    rng = np.random.default_rng(42)
    index = months("2005-01", count)
    returns = pd.DataFrame(
        rng.normal(0.005, 0.04, size=(count, len(dataset.ASSETS))),
        index=index,
        columns=dataset.ASSETS,
    )
    returns.loc[: pd.Period("2014-12", freq="M"), "bitcoin"] = (
        np.nan
    )  # joins late, as in the real data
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


def test_walk_forward_starts_after_sixty_months_and_bitcoin_joins_late() -> None:
    returns, money = made_up_data()
    predictions = model.walk_forward(returns, money, with_liquidity=True)
    # 60 target months from 2008-01 end in 2012-12, published two months later, at the
    # end of February 2013. Rows are indexed by the month the prediction is made in.
    assert str(predictions.index.min()) == "2013-02"
    # Bitcoin's inputs are complete from 2015-12 (12 months of returns from 2015-01).
    # Its 36th usable month is 2018-11, which may be learned from at the end of 2019-02.
    assert str(predictions["bitcoin"].first_valid_index()) == "2019-02"


def test_walk_forward_never_uses_later_data() -> None:
    returns, money = made_up_data()
    decision = pd.Period("2014-06", freq="M")
    before = model.walk_forward(returns, money, with_liquidity=True).loc[[decision]]

    # Change everything that was not yet known at the end of June 2014: every
    # return after June (after April for real estate), and liquidity after May.
    rng = np.random.default_rng(7)
    changed_returns, changed_money = returns.copy(), money.copy()
    later = changed_returns.index > decision
    changed_returns.loc[later] = rng.normal(0, 0.1, size=changed_returns.loc[later].shape)
    changed_returns.loc[changed_returns.index > decision - 2, "real_estate"] = 0.5
    changed_money.loc[changed_money.index > decision - 1] = 99.0

    after = model.walk_forward(changed_returns, changed_money, with_liquidity=True).loc[[decision]]
    pd.testing.assert_frame_equal(before, after)


def test_tilt_gives_shares_only_to_classes_expected_to_beat_the_average() -> None:
    shares = model.tilt(pd.Series({"gold": 0.03, "bonds": 0.01, "equities": -0.02}))
    assert shares.to_dict() == pytest.approx({"gold": 0.75, "bonds": 0.25, "equities": 0.0})
    equal = model.tilt(pd.Series({"gold": -0.01, "bonds": -0.02}))
    assert equal.to_dict() == pytest.approx({"gold": 0.5, "bonds": 0.5})


# ---------- the measures ----------


def test_perfect_predictions_hit_and_have_a_rank_correlation_of_one() -> None:
    index = months("2010-01", 3)
    returns = pd.DataFrame(
        {"a": [0.0, 0.03, 0.0], "b": [0.0, 0.02, 0.0], "c": [0.0, 0.01, 0.0]}, index=index
    )
    perfect = pd.DataFrame({"a": [3.0], "b": [2.0], "c": [1.0]}, index=index[:1])
    reversed_ = pd.DataFrame({"a": [1.0], "b": [2.0], "c": [3.0]}, index=index[:1])
    good = evaluate.score(perfect, returns).iloc[0]
    bad = evaluate.score(reversed_, returns).iloc[0]
    assert (good["hit"], good["ic"], bad["hit"], bad["ic"]) == (1.0, 1.0, 0.0, -1.0)


def test_a_month_is_not_scored_until_every_predicted_class_has_a_return() -> None:
    index = months("2010-01", 3)
    returns = pd.DataFrame(
        {
            "a": [0.0, 0.03, 0.0],
            "b": [0.0, 0.02, 0.0],
            "c": [0.0, 0.01, 0.0],
            "d": [0.0, None, 0.0],
        },
        index=index,
    )
    predictions = pd.DataFrame({"a": [3.0], "b": [2.0], "c": [1.0], "d": [4.0]}, index=index[:1])
    assert evaluate.score(predictions, returns).empty


def test_chance_is_one_over_the_number_of_classes() -> None:
    scores = pd.DataFrame({"hit": [1.0, 0.0], "ic": [0.5, -0.5], "classes": [4.0, 5.0]})
    summary = evaluate.summarise(scores)
    assert summary.chance == pytest.approx((1 / 4 + 1 / 5) / 2)
    assert summary.hit_rate == 0.5 and summary.mean_ic == 0.0
