"""The numbers the briefing is given, computed from data/raw/ and results/.

The LLM is handed these numbers and told never to recall others (decision 0041),
so every figure a briefing may state is computed here. Returns and changes are
in percent, rounded to one decimal, so the LLM can copy them instead of
working them out.

facts() returns one dictionary:
- briefing_month: the latest month any asset class has data for;
- start: the starting month (decision 0006: 2008-01). Growth is measured from
  the end of the month before it, so the start month's own return counts;
- latest: each class's last three monthly returns, each with its month;
- past_12_months: each class's return over the 12 months to its latest month;
- by_year: each class's return per calendar year, and how many months it covers;
- since_start: each class's growth as an index (100 at the base month);
- against_money: that index divided by US M2's index over the same months
  (decision 0040). Above 100, the class grew faster than the money supply;
- liquidity: the latest balance sheets of the three central banks and their
  total, US M2, the federal funds rate, and how each changed;
- balance_sheets_by_year: each central bank's change per calendar year, in
  US dollars and in its own currency;
- prediction: the model's newest prediction (results/latest_prediction.json)
  and, if its month is over, what is known of that month so far;
- model_record: how the model did in its test, from results/e001_summary.json,
  refused if those results no longer match the recorded E001;
- what_each_class_is: what each series measures, so that the briefing does not
  call a US index "global" or a monthly average a month-end price.

The money measure is US M2 (minor-decisions.md, 2026-12-07), as decision 0040
left open between M2 and the central banks' total.

Nothing here is written to results/, because these are downloaded values.
"""

import datetime as dt
import itertools
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from following_money import dataset, model, report_page

RESULTS = Path(__file__).resolve().parent.parent / "results"

# How many of the latest monthly returns the briefing gets per class.
RECENT_MONTHS = 3

BANKS = {"fed": "Federal Reserve", "ecb": "European Central Bank", "boj": "Bank of Japan"}

# Each bank's balance sheet in its own currency, in the table of dataset.liquidity.
OWN_CURRENCY = {"fed": "fed", "ecb": "ecb_eur", "boj": "boj_jpy"}

# What each series measures (decision 0034 and dataset.py), for the LLM.
WHAT_EACH_CLASS_IS = {
    "equities": "developed-market shares (Fama-French developed markets), total return "
    "including dividends, month-end",
    "bonds": "a 10-year US Treasury bond, approximate total return (interest plus price "
    "change) worked out from its month-end yield",
    "gold": "gold in US dollars, change in the monthly average price (World Bank)",
    "commodities": "the World Bank's total commodity price index, change in the monthly average",
    "bitcoin": "Bitcoin in US dollars (Coinbase), month-end price; data from December 2014",
    "real_estate": "US house prices (FHFA purchase-only index, seasonally adjusted), "
    "published about two months late",
}
COMPARABILITY = (
    "Equities and bonds include income (dividends, interest); the other four are prices "
    "only, so growth since the start favours equities and bonds. Gold and commodities are "
    "monthly averages, so their monthly and yearly changes can differ from month-end figures."
)


def percent(fraction: float) -> float:
    """A fraction such as 0.01234 as a percentage rounded to one decimal: 1.2."""
    return round(100 * fraction, 1)


def index_from_returns(returns: "pd.Series[float]", start: "pd.Period") -> "pd.Series[float]":
    """Growth from monthly returns as an index: 100 at the month before the first return.

    The first return used is the one for `start`, or for the first month after
    it with data (Bitcoin's starts in 2015). Each later value compounds the
    month's return: 100, 100 * (1 + r1), 100 * (1 + r1) * (1 + r2), ...
    """
    months = pd.PeriodIndex(returns.index)
    used = returns[months >= start].dropna()
    levels = 100 * (1 + used).cumprod()
    base = pd.PeriodIndex(used.index)[0] - 1
    return pd.concat([pd.Series([100.0], index=pd.PeriodIndex([base])), levels])


def index_from_levels(levels: "pd.Series[float]", start: "pd.Period") -> "pd.Series[float]":
    """A level series (M2, a balance sheet) as an index: 100 at the month before `start`."""
    months = pd.PeriodIndex(levels.index)
    used = levels[months >= start - 1].dropna()
    return 100 * used / float(used.iloc[0])


def against_money(asset_index: "pd.Series[float]", m2: "pd.Series[float]") -> dict[str, Any]:
    """The asset class's index divided by M2's over the same months, times 100 (decision 0040).

    M2 is indexed to 100 at the asset's own base month, so Bitcoin is compared
    with the money supply from 2014-12, not from 2007-12. The ratio is taken at
    the latest month both have.
    """
    m2_known = m2.dropna()
    base = pd.PeriodIndex(asset_index.index)[0]
    common = pd.PeriodIndex(asset_index.index).intersection(pd.PeriodIndex(m2_known.index))
    last = common.max()
    m2_base, m2_last = m2_known.reindex(pd.PeriodIndex([base, last])).to_numpy(dtype=float)
    m2_index = 100 * m2_last / m2_base
    asset = float(asset_index.reindex(pd.PeriodIndex([last])).to_numpy(dtype=float)[0])
    return {
        "from": str(base),
        "month": str(last),
        "asset_index": round(asset, 1),
        "m2_index": round(m2_index, 1),
        "ratio_index": round(100 * asset / m2_index, 1),
    }


def by_year(returns: "pd.Series[float]", start: "pd.Period") -> dict[str, dict[str, float | int]]:
    """The compounded return per calendar year from `start`, and how many months it covers.

    A year with fewer than 12 months (the first year of Bitcoin, the current
    year) is still reported, with its count, so it is not read as a full year.
    """
    months = pd.PeriodIndex(returns.index)
    used = returns[months >= start].dropna()
    years = pd.PeriodIndex(used.index).year
    grouped = (1 + used).groupby(years)
    growth, count = grouped.prod(), grouped.size()
    return {
        str(year): {"return": percent(float(g) - 1), "months": int(n)}
        for year, g, n in zip(
            growth.index, growth.to_numpy(dtype=float), count.to_numpy(), strict=True
        )
    }


def asset_facts(
    returns: "pd.DataFrame", money: "pd.DataFrame", start: "pd.Period"
) -> dict[str, Any]:
    """The facts about the six asset classes: latest, past 12 months, by year, growth, against money."""
    latest: dict[str, dict[str, float]] = {}
    past_12: dict[str, dict[str, Any]] = {}
    years: dict[str, Any] = {}
    since: dict[str, dict[str, Any]] = {}
    money_ratio: dict[str, dict[str, Any]] = {}
    for asset in dataset.ASSETS:
        known = returns[asset].dropna()
        recent = known.iloc[-RECENT_MONTHS:]
        latest[asset] = {
            str(month): percent(float(r))
            for month, r in zip(recent.index, recent.to_numpy(dtype=float), strict=True)
        }
        last_12 = known.iloc[-12:]
        past_12[asset] = {
            "to": str(pd.PeriodIndex(known.index)[-1]),
            "return": percent(float(np.prod(1 + last_12.to_numpy(dtype=float))) - 1),
        }
        years[asset] = by_year(known, start)
        index = index_from_returns(known, start)
        months = pd.PeriodIndex(index.index)
        since[asset] = {
            "from": str(months[0]),
            "to": str(months[-1]),
            "index": round(float(index.iloc[-1]), 1),
        }
        money_ratio[asset] = against_money(index, money["m2"])
    return {
        "latest": latest,
        "past_12_months": past_12,
        "by_year": years,
        "since_start": since,
        "against_money": money_ratio,
    }


def change(levels: "pd.Series[float]", months: int) -> float:
    """The percentage change of the last known value over the given number of months."""
    known = levels.dropna()
    return percent(float(known.iloc[-1]) / float(known.iloc[-1 - months]) - 1)


def last_month(series: "pd.Series[float]") -> str:
    """The last month a series has a value for."""
    return str(pd.PeriodIndex(series.dropna().index)[-1])


def liquidity_facts(money: "pd.DataFrame", start: "pd.Period") -> dict[str, Any]:
    """The latest liquidity figures and how they changed, from the table of dataset.liquidity.

    The balance sheets are in US dollars, so the ECB's and the Bank of Japan's
    also move with the exchange rate; the note says so for the LLM, and their
    12-month change is also given in their own currency. Each figure carries its
    own month, in case one series is published later than the others.
    """
    total = money["total"].dropna()
    share = money["fed_share"].dropna()
    m2 = money["m2"].dropna()
    return {
        "note": "Balance sheets in billions of US dollars. The ECB's and the Bank of Japan's "
        "also move with the exchange rate, not only with the central bank's own actions.",
        "three_central_banks_total": {
            "month": last_month(total),
            "billions_usd": round(float(total.iloc[-1])),
            "change_1_month": change(total, 1),
            "change_12_months": change(total, 12),
            "index_since_start": round(float(index_from_levels(total, start).iloc[-1]), 1),
        },
        "per_bank": {
            name: {
                "month": last_month(money[column]),
                "billions_usd": round(float(money[column].dropna().iloc[-1])),
                "change_12_months_in_usd": change(money[column], 12),
                "change_12_months_in_own_currency": change(money[OWN_CURRENCY[column]], 12),
                "index_since_start_in_usd": round(
                    float(index_from_levels(money[column], start).iloc[-1]), 1
                ),
            }
            for column, name in BANKS.items()
        },
        "fed_share_of_total": {
            "month": last_month(share),
            "now": percent(float(share.iloc[-1])),
            "12_months_before": percent(float(share.iloc[-13])),
        },
        "us_m2": {
            "month": last_month(m2),
            "billions_usd": round(float(m2.iloc[-1])),
            "change_12_months": change(m2, 12),
            "index_since_start": round(float(index_from_levels(m2, start).iloc[-1]), 1),
        },
        "fed_funds_rate_monthly_average": {
            "month": last_month(money["fed_funds"]),
            "percent": round(float(money["fed_funds"].dropna().iloc[-1]), 2),
        },
    }


def balance_sheets_by_year(money: "pd.DataFrame", start: "pd.Period") -> dict[str, dict[str, Any]]:
    """Each central bank's change per calendar year, December to December.

    Given in billions of US dollars and in percent of its own currency (euro,
    yen). The dollar change of the ECB and the Bank of Japan also holds the
    exchange rate's move; the change in its own currency is the one that shows
    what the bank itself did (the Bank of Japan's balance sheet grew in yen in
    2023 but fell in dollars). The latest year runs only to the latest month
    with data, and says so in "to" and "months".
    """
    columns = [*BANKS, "total", "ecb_eur", "boj_jpy"]
    table = money.loc[pd.PeriodIndex(money.index) >= start - 1, columns].dropna()
    years = pd.PeriodIndex(table.index).year
    changes: dict[str, dict[str, Any]] = {}
    for previous, year in itertools.pairwise(sorted(set(years))):
        before = table[years == previous].iloc[-1]
        rows = table[years == year]
        after = rows.iloc[-1]
        entry: dict[str, Any] = {
            "to": str(pd.PeriodIndex(rows.index)[-1]),
            "months": len(rows),
            "three_banks_change_billions_usd": round(float(after["total"] - before["total"])),
        }
        for column, name in BANKS.items():
            own = OWN_CURRENCY[column]
            entry[name] = {
                "change_billions_usd": round(float(after[column] - before[column])),
                "change_own_currency_percent": percent(float(after[own] / before[own]) - 1),
            }
        changes[str(year)] = entry
    return changes


def prediction_facts(results: Path, today: dt.date, returns: "pd.DataFrame") -> dict[str, Any]:
    """The model's newest prediction, in percent, and what is known so far of the month it predicts.

    The prediction was computed when E001 last ran, from the data as revised
    then, so it is not exactly the forecast that could have been made at the
    end of its month. When the predicted month is over, the returns already
    published for it are given, so the briefing compares the two instead of
    presenting as open a forecast that has partly come true or failed.
    """
    latest = json.loads((results / "latest_prediction.json").read_text(encoding="utf-8"))
    predicts = pd.Period(latest["predicts"], freq="M")
    row = returns.reindex(pd.PeriodIndex([predicts])).iloc[0]
    actual = {
        asset: None if pd.isna(row[asset]) else percent(float(row[asset]))
        for asset in dataset.ASSETS
    }
    missing = [asset for asset, value in actual.items() if value is None]
    return {
        "made_at_end_of": latest["made_at_end_of"],
        "how_it_was_made": "from the data as revised when the model was last run, not as "
        "first published",
        "predicts": latest["predicts"],
        "predicted_month_is_over": predicts < pd.Period(today, freq="M"),
        "ranking_best_first": latest["ranking"],
        "predicted_return_minus_the_six_class_average_percent": {
            asset: round(100 * value, 2)
            for asset, value in latest["predicted_relative_return"].items()
        },
        "where_the_money_should_flow_percent": {
            asset: percent(share) for asset, share in latest["suggested_shares"].items()
        },
        "outcome_so_far": {
            "returns_in_the_predicted_month_percent": actual,
            "classes_without_data_yet": missing,
            "can_be_scored": not missing,
        },
    }


def model_record(results: Path) -> dict[str, Any]:
    """How the model did in its test (E001), in the terms a business reader needs.

    Refuses (report_page.check_recorded raises ValueError) if results/ no
    longer say what E001 recorded, as after a new run: the verdicts here are
    the recorded ones, and must not be shown next to figures they were not
    given for. The caveats are E001's own (knowledge/experiments.md).
    """
    summary = json.loads((results / "e001_summary.json").read_text(encoding="utf-8"))
    report_page.check_recorded(summary)
    methods = summary["methods"]
    full, rule, trend = methods["full"], methods["momentum"], methods["trend_only"]
    error = math.sqrt(full["hit_rate"] * (1 - full["hit_rate"]) / full["months"])
    return {
        "test": f"month by month, {summary['scored_months']}, {full['months']} months",
        "picked_the_best_class_percent_of_months": {
            "model": percent(full["hit_rate"]),
            "model_without_liquidity": percent(trend["hit_rate"]),
            "simple_rule_last_months_best_stays_best": percent(rule["hit_rate"]),
            "chance": percent(full["chance"]),
        },
        "hit_rate_standard_error_points": percent(error),
        "ranking_skill_mean_rank_correlation": {
            "model": round(full["mean_ic"], 3),
            "simple_rule": round(rule["mean_ic"], 3),
        },
        "verdicts": {
            "does the model predict next month's best class": report_page.RECORDED["a"],
            "does liquidity add to the prediction": report_page.RECORDED["b"],
        },
        "simple_rule_did_as_well_or_better_on_both_measures": bool(
            rule["hit_rate"] >= full["hit_rate"] and rule["mean_ic"] >= full["mean_ic"]
        ),
        "caveats": [
            "Hit rates that differ by less than about two standard errors are within the noise.",
            (
                "The test could only have detected a large improvement from liquidity, so "
                "'not supported' does not mean that liquidity does not matter."
            ),
            (
                "The model starts predicting Bitcoin in 2019-03, after 36 months of its data, "
                "which begins in 2015. Most of its edge over chance came after that, largely "
                "from choosing Bitcoin."
            ),
        ],
    }


def facts(
    returns: "pd.DataFrame",
    money: "pd.DataFrame",
    today: dt.date,
    start: "pd.Period" = model.START,
    results: Path = RESULTS,
    finished_before: "pd.Period | None" = None,
) -> dict[str, Any]:
    """Everything the briefing is given about the data and the model (see the module docstring).

    `finished_before` is the first month that may not be complete in the data:
    the month the files were downloaded in. Rows from it on are dropped, so a
    briefing run in a later month on old files does not report part of a month
    as the whole of it.
    """
    if finished_before is not None:
        returns = returns[pd.PeriodIndex(returns.index) < finished_before]
        money = money[pd.PeriodIndex(money.index) < finished_before]
    last_months = [pd.PeriodIndex(returns[a].dropna().index)[-1] for a in dataset.ASSETS]
    return {
        "today": str(today),
        "briefing_month": str(max(last_months)),
        "start": str(start),
        "what_each_class_is": WHAT_EACH_CLASS_IS,
        "comparability": COMPARABILITY,
        **asset_facts(returns, money, start),
        "liquidity": liquidity_facts(money, start),
        "balance_sheets_by_year": balance_sheets_by_year(money, start),
        "prediction": prediction_facts(results, today, returns),
        "model_record": model_record(results),
    }
