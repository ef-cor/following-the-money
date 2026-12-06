"""Runs experiment E003 (knowledge/experiments.md): Chronos-3, zero-shot, against E001's ridge.

    uv run --group neural python -m following_money.run_e003

It reads the files in data/raw/ (no download, and no --refresh: E003 must use
E001's data), fits E001's ridge, trend-only model and momentum again, and stops
unless they score exactly as E001 recorded. Then it forecasts every decision
month and class the ridge predicts, with Chronos-3 alone and with the liquidity
inputs, and with the "context mean" stand-in; forecasts the whole run without
liquidity a second time, in the same batches, to check that the forecasts are
identical; scores everything with E001's functions; and writes
results/e003_summary.json and results/e003_scores.csv.
No downloaded data values are written, only measures.

The forecaster is a parameter of run_e003(), so the tests run the whole thing
with a stand-in and need neither torch nor the network.
"""

import argparse
import importlib.metadata
import json
import math
import time
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from following_money import dataset, evaluate, model, pretrained, run

RESULTS = run.RESULTS

# The first predicted month with Bitcoin among the classes (E001's split).
BITCOIN_JOINS = pd.Period("2019-03", freq="M")

# The methods scored, in the order they are reported.
METHODS = ["chronos_alone", "chronos_with_liquidity", "context_mean", "ridge", "momentum"]


def check_e001(scores: dict[str, "pd.DataFrame"], results: Path = RESULTS) -> None:
    """Stop unless the ridge, trend only and momentum, fitted again, score as E001 recorded.

    The ridge is compared month by month with results/e001_scores.csv
    (run.check_same_as_recorded); trend only and momentum, which that check
    does not cover, by their headline measures in results/e001_summary.json.
    """
    run.check_same_as_recorded("E001", scores["full"], results)
    recorded = json.loads((results / "e001_summary.json").read_text(encoding="utf-8"))["methods"]
    for name in ("trend_only", "momentum"):
        found = asdict(evaluate.summarise(scores[name]))
        for key, value in recorded[name].items():
            if not math.isclose(found[key], value, rel_tol=0, abs_tol=1e-12):
                raise RuntimeError(
                    f"E001's {name} no longer scores as results/e001_summary.json says ({key})."
                )


def restrict(predictions: "pd.DataFrame", ridge: "pd.DataFrame") -> "pd.DataFrame":
    """Only the ridge's months and classes, as returns relative to their mean.

    As E001 does for momentum, so that every method is scored on the same
    months and classes. Subtracting the mean changes no ranking.
    """
    same = predictions.reindex(ridge.index).where(ridge.notna())
    return model.relative_returns(same)


def ranking_similarity(a: "pd.DataFrame", b: "pd.DataFrame", rows: "pd.Index") -> float:
    """The mean rank correlation between two tables of forecasts, row by row, over `rows`.

    `rows` are the decision months whose predicted month is scored, so the
    figure covers the same months as the verdicts. A month in which either side
    ranks fewer than two classes, or puts them all level (no rank correlation),
    is left out instead of turning the mean into NaN.
    """
    values = []
    for month in rows:
        row_a, row_b = a.loc[[month]].iloc[0], b.loc[[month]].iloc[0]
        both = row_a.notna() & row_b.notna()
        if both.sum() >= 2:
            value = evaluate.rank_correlation(
                row_a[both].to_numpy(dtype=float), row_b[both].to_numpy(dtype=float)
            )
            if not math.isnan(value):
                values.append(value)
    return float(np.mean(values))


def check_same_cells(scores: dict[str, "pd.DataFrame"]) -> None:
    """Stop unless every method is scored on the same months with the same number of classes.

    A method with a missing forecast in some cell would be scored on fewer
    classes that month, against a different chance, without anything showing it.
    """
    ridge = scores["ridge"]
    for name, table in scores.items():
        same = table.index.equals(ridge.index) and table["classes"].equals(ridge["classes"])
        if not same:
            raise RuntimeError(f"{name} is not scored on the ridge's months and classes.")


def paired(a: "pd.DataFrame", b: "pd.DataFrame") -> dict[str, Any]:
    """The monthly IC difference a - b (run.ic_difference) and the same counted by calendar years.

    Both rankings lean on slowly moving class averages, so neighbouring months
    are not independent and the monthly t overstates the evidence; the yearly
    count is the cautious one, as in E002's entry.
    """
    common = a.index.intersection(b.index)
    difference = a.loc[common, "ic"] - b.loc[common, "ic"]
    return {
        **run.ic_difference(a, b),
        "by_calendar_year": run.calendar_years(pd.DataFrame({"ic": difference})),
    }


def methods_on(scores: dict[str, "pd.DataFrame"], keep: "np.ndarray") -> dict[str, Any]:
    """Each method's headline measures on some of the scored months (`keep` marks them)."""
    first = next(iter(scores.values()))
    within = {name: s[keep] for name, s in scores.items()}
    return {
        "scored_months": run.span(first.index[keep]),
        "methods": run.summaries(within),
    }


def holding(
    predictions: "pd.DataFrame", returns: "pd.DataFrame", risk_free: "pd.Series[float]"
) -> dict[str, dict[str, float]]:
    """Holding the predicted best class against holding all equally (secondary, as in E001)."""
    monthly = evaluate.holding_returns(predictions, returns)
    return {
        str(column): evaluate.performance(monthly[column], risk_free) for column in monthly.columns
    }


def versions() -> dict[str, str]:
    """The installed versions of the packages that run the model, or "not installed"."""
    found = {}
    for package in ("chronos-forecasting", "torch", "transformers"):
        try:
            found[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            found[package] = "not installed"
    return found


def run_e003(
    make_forecaster: Callable[[], pretrained.Forecaster] = pretrained.chronos_forecaster,
    results: Path = RESULTS,
    write: bool = True,
) -> dict[str, Any]:
    """Run E003 and return its summary; with write, also save it and the scores to `results`."""
    returns, money, risk_free = dataset.load()
    ridge, e001_scores = run.methods(returns, money, model.START)
    check_e001(e001_scores, results)
    decisions = pretrained.decisions_of(ridge)

    forecaster = make_forecaster()
    started = time.time()
    alone = pretrained.walk_forward_pretrained(returns, money, decisions, forecaster, False)
    with_liquidity = pretrained.walk_forward_pretrained(returns, money, decisions, forecaster, True)
    seconds = time.time() - started
    mean = pretrained.walk_forward_pretrained(
        returns, money, decisions, pretrained.context_mean, False
    )
    # The repeat check: the same contexts in the same batches, so the forecasts must be identical.
    again = pretrained.walk_forward_pretrained(returns, money, decisions, forecaster, False)

    predictions = {
        "chronos_alone": restrict(alone, ridge),
        "chronos_with_liquidity": restrict(with_liquidity, ridge),
        "context_mean": restrict(mean, ridge),
        "ridge": ridge,
        "momentum": model.momentum(returns).reindex(ridge.index).where(ridge.notna()),
    }
    scores = {name: evaluate.score(predictions[name], returns) for name in METHODS}
    check_same_cells(scores)
    predicted = pd.PeriodIndex(scores["ridge"].index)
    scored_decisions = predicted - 1
    alone_scores = scores["chronos_alone"]
    alone_ranks = alone.rank(axis=1).to_numpy()
    summary: dict[str, Any] = {
        "experiment": "E003",
        "model": {
            "id": pretrained.MODEL_ID,
            "revision": pretrained.REVISION,
            "device": "cpu",
            "versions": versions(),
            "seconds_for_both_runs": round(seconds),
        },
        "scored_months": run.span(predicted),
        "methods": run.summaries(scores),
        "differences": {
            "d_chronos_alone_minus_ridge": paired(alone_scores, scores["ridge"]),
            "d_chronos_alone_minus_momentum": paired(alone_scores, scores["momentum"]),
            "e_with_liquidity_minus_alone": paired(scores["chronos_with_liquidity"], alone_scores),
            "with_liquidity_minus_ridge": paired(scores["chronos_with_liquidity"], scores["ridge"]),
            "with_liquidity_minus_momentum": paired(
                scores["chronos_with_liquidity"], scores["momentum"]
            ),
        },
        "splits": {
            "before_bitcoin": methods_on(scores, (predicted < BITCOIN_JOINS)),
            "from_bitcoin": methods_on(scores, (predicted >= BITCOIN_JOINS)),
            "inside_training_period": methods_on(scores, (predicted <= pretrained.TRAINING_CUTOFF)),
            "after_training_cutoff": methods_on(scores, (predicted > pretrained.TRAINING_CUTOFF)),
        },
        "calendar_years": {
            "chronos_alone": run.calendar_years(alone_scores),
            "ridge": run.calendar_years(scores["ridge"]),
        },
        "ranking_similarity_of_chronos_alone": {
            other: ranking_similarity(
                predictions["chronos_alone"], predictions[other], scored_decisions
            )
            for other in ("momentum", "context_mean", "ridge", "chronos_with_liquidity")
        },
        "ic_per_asset_class": {
            name: evaluate.asset_correlations(predictions[name], returns)
            for name in ("chronos_alone", "chronos_with_liquidity")
        },
        "holding": {
            name: holding(predictions[name], returns, risk_free)
            for name in ("chronos_alone", "chronos_with_liquidity")
        },
        "repeat_check": {
            "run": "chronos_alone, every decision month, forecast twice",
            "identical": bool(np.array_equal(again.to_numpy(), alone.to_numpy(), equal_nan=True)),
            "largest_difference": float(np.nanmax(np.abs(again.to_numpy() - alone.to_numpy()))),
            "rankings_identical": bool(
                np.array_equal(again.rank(axis=1).to_numpy(), alone_ranks, equal_nan=True)
            ),
        },
    }
    if write:
        results.mkdir(exist_ok=True)
        text = json.dumps(run.without_nan(summary), indent=2)
        (results / "e003_summary.json").write_text(text + "\n")
        table = pd.concat({name: scores[name] for name in METHODS}, axis=1)
        table.to_csv(results / "e003_scores.csv", index_label="predicted_month")
    return summary


def report(summary: dict[str, Any]) -> str:
    """The summary's headline figures as readable text."""
    lines = [f"E003, scored months {summary['scored_months']}, model {summary['model']}", ""]
    lines.append(f"{'method':<24}{'months':>8}{'hit rate':>10}{'chance':>9}{'mean IC':>10}{'t':>7}")
    for name, m in summary["methods"].items():
        lines.append(
            f"{name:<24}{m['months']:>8}{m['hit_rate']:>10.3f}{m['chance']:>9.3f}"
            f"{m['mean_ic']:>10.3f}{m['ic_t']:>7.2f}"
        )
    lines.append("")
    for name, d in summary["differences"].items():
        lines.append(
            f"{name}: mean {d['mean_ic_difference']:.3f}, t {d['t']:.2f}, {d['months']} months"
        )
    lines += ["", f"Ranking similarity: {summary['ranking_similarity_of_chronos_alone']}"]
    lines.append(f"Repeat check: {summary['repeat_check']}")
    return "\n".join(lines)


def main() -> None:
    # No options at all: E003 must use E001's files, so --refresh is refused.
    argparse.ArgumentParser(description="Run experiment E003 (no options).").parse_args()
    print(report(run_e003()))


if __name__ == "__main__":
    main()
