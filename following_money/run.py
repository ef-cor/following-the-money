"""Runs experiments E001 and E002 (knowledge/experiments.md) and writes their results.

    uv run python -m following_money.run                    E001, from the files in data/raw/
    uv run python -m following_money.run --experiment E002  E002, from the same files
    uv run python -m following_money.run --refresh          download every series again first

Both experiments run the full model, the model without liquidity and the
momentum baseline. They differ only in the first month the models learn from
(EXPERIMENTS). Each prints its measures and writes to results/:

- <id>_summary.json   the measures of each method and the inputs of the verdicts
- <id>_scores.csv     per predicted month: hit and rank correlation of each method
- latest_prediction.json  the newest prediction, its ranking and the suggested
                      shares, for the briefing (decision 0032). Only the model of
                      record (MODEL_OF_RECORD, E001) writes it.

An experiment that names another in `compare_with` (E002) also fits that one's
full model again in the same run, on the same files, compares the two on the
months both score, and adds the checks its entry asks for (comparison()).

No downloaded data values are written, only the model's outputs and measures.
"""

import argparse
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from following_money import dataset, evaluate, model

RESULTS = Path(__file__).resolve().parent.parent / "results"


@dataclass(frozen=True)
class Experiment:
    """How one experiment of knowledge/experiments.md is run.

    - start: the first target month the models learn from (model.walk_forward);
    - compare_with: an earlier experiment whose full model is fitted again in
      the same run and compared on the months both score, or None.
    """

    start: "pd.Period"
    compare_with: str | None = None


EXPERIMENTS = {
    "E001": Experiment(start=model.START),
    # 2004-02 is the first target month with every input: WALCL starts in 2002-12,
    # and the 12-month liquidity change, used one month late, needs it (E002's entry).
    "E002": Experiment(start=pd.Period("2004-02", freq="M"), compare_with="E001"),
}

# The experiment whose newest prediction feeds the briefing (decision 0032). E002's
# entry keeps E001 as the model of record whatever E002 shows.
MODEL_OF_RECORD = "E001"

# E002's check of how much the liquidity inputs moved before 2008: the spread of
# each input over the decision months before this one, against this one and later.
SPREAD_SPLIT = pd.Period("2008-01", freq="M")


def run(refresh: bool = False, experiment: str = MODEL_OF_RECORD) -> dict[str, object]:
    """Run one experiment and return its summary (also written to results/).

    An experiment compared with an earlier one must use that one's data, so it
    refuses `refresh`, and it stops if the earlier experiment's model, fitted
    again here, no longer scores as its committed results say (check_same_as_recorded).
    """
    setup = EXPERIMENTS[experiment]
    if setup.compare_with is not None and refresh:
        raise ValueError(
            f"{experiment} must use the files {setup.compare_with} used; run it without --refresh."
        )
    returns, money, risk_free = dataset.load(refresh)
    full, scores = methods(returns, money, setup.start)
    holding = evaluate.holding_returns(full, returns)

    summary: dict[str, object] = {
        "experiment": experiment,
        "scored_months": span(scores["full"].index),
        "methods": summaries(scores),
        "liquidity_adds": ic_difference(scores["full"], scores["trend_only"]),
        "ic_per_asset_class": evaluate.asset_correlations(full, returns),
        "holding": {
            column: evaluate.performance(holding[column], risk_free) for column in holding.columns
        },
        "last_month_with_data": {
            asset: str(returns[asset].dropna().index.max()) for asset in dataset.ASSETS
        },
    }
    if setup.compare_with is not None:
        other_start = EXPERIMENTS[setup.compare_with].start
        other_full = model.walk_forward(returns, money, with_liquidity=True, start=other_start)
        other_scores = evaluate.score(other_full, returns)
        check_same_as_recorded(setup.compare_with, other_scores)
        summary.update(
            comparison(returns, money, experiment, full, scores, other_full, other_scores)
        )

    RESULTS.mkdir(exist_ok=True)
    prefix = experiment.lower()
    text = json.dumps(without_nan(summary), indent=2)
    (RESULTS / f"{prefix}_summary.json").write_text(text + "\n")
    table = pd.concat({name: s for name, s in scores.items()}, axis=1)
    table.to_csv(RESULTS / f"{prefix}_scores.csv", index_label="predicted_month")
    if experiment == MODEL_OF_RECORD:
        (RESULTS / "latest_prediction.json").write_text(json.dumps(latest(full), indent=2) + "\n")
    return summary


def methods(
    returns: "pd.DataFrame", money: "pd.DataFrame", start: "pd.Period"
) -> tuple["pd.DataFrame", dict[str, "pd.DataFrame"]]:
    """The full model's predictions, and the scores of the full model, trend only and momentum.

    `start` is the first target month the two regressions learn from.
    """
    full = model.walk_forward(returns, money, with_liquidity=True, start=start)
    trend_only = model.walk_forward(returns, money, with_liquidity=False, start=start)
    # The baseline ranks the same classes as the full model, in the same months.
    momentum = model.momentum(returns).reindex(full.index).where(full.notna())
    predictions = {"full": full, "trend_only": trend_only, "momentum": momentum}
    return full, {name: evaluate.score(p, returns) for name, p in predictions.items()}


def span(months: "pd.Index") -> str:
    """The first and last month of an index, as "YYYY-MM to YYYY-MM"."""
    return f"{months.min()} to {months.max()}"


def summaries(scores: dict[str, "pd.DataFrame"]) -> dict[str, dict[str, Any]]:
    """The headline measures (evaluate.summarise) of each method."""
    return {name: asdict(evaluate.summarise(s)) for name, s in scores.items()}


def ic_difference(a: "pd.DataFrame", b: "pd.DataFrame") -> dict[str, Any]:
    """The monthly IC of a minus that of b, on the months both score: count, mean and t.

    This is the input of the verdicts that ask whether one model ranks better
    than another: E001's (b) (full against trend only) and E002's (c) (E002's
    full model against E001's).
    """
    common = a.index.intersection(b.index)
    difference = a.loc[common, "ic"] - b.loc[common, "ic"]
    return {
        "months": len(difference.dropna()),
        "mean_ic_difference": float(difference.mean()),
        "t": evaluate.t_statistic(difference),
    }


def part(scores: dict[str, "pd.DataFrame"], months: "pd.Index") -> dict[str, Any]:
    """Each method's measures and the liquidity difference on some of the scored months only."""
    within = {name: s[s.index.isin(months)] for name, s in scores.items()}
    return {
        "scored_months": span(within["full"].index),
        "methods": summaries(within),
        "liquidity_adds": ic_difference(within["full"], within["trend_only"]),
    }


def calendar_years(scores: "pd.DataFrame") -> dict[str, Any]:
    """The mean of the "ic" column per calendar year, with each year counted as one observation.

    Months within a year are not independent evidence about liquidity, which
    moves slowly, so this count is the more cautious one (E001's entry: t 1.36
    by years against 1.85 by months). "t" is the mean of the yearly means over
    its standard error. The yearly means are rounded to 10 decimals first: rank
    correlations of five or six classes are fractions such as 9/35, so a year
    can sum to exactly zero, and rounding error must not count it as positive
    (E001's 2022). Used for a method's IC, and for a difference of two ICs.
    """
    years = pd.Index([str(month)[:4] for month in scores.index], name="year")
    by_year = scores["ic"].groupby(years).mean().round(10)
    return {
        "years": len(by_year),
        "positive": int((by_year > 0).sum()),
        "zero": int((by_year == 0).sum()),
        "t": evaluate.t_statistic(by_year),
        "mean_ic_by_year": {str(year): float(value) for year, value in by_year.items()},
    }


def liquidity_spread(money: "pd.DataFrame", start: "pd.Period") -> dict[str, dict[str, float]]:
    """The standard deviation of each liquidity input before SPREAD_SPLIT and from it on.

    "Before" covers the decision months from start - 1, the first one whose
    target is learned from. A small spread before 2008 means those months teach
    the model little about liquidity, whatever their number.
    """
    table = model.liquidity_inputs(money)
    months = pd.PeriodIndex(table.index)
    before = table[(months >= start - 1) & (months < SPREAD_SPLIT)]
    after = table[months >= SPREAD_SPLIT]
    before_label = f"{start - 1} to {SPREAD_SPLIT - 1}"
    after_label = f"{SPREAD_SPLIT} on"
    return {
        str(column): {
            before_label: float(before[column].std()),
            after_label: float(after[column].std()),
        }
        for column in table.columns
    }


def check_same_as_recorded(
    experiment: str, scores: "pd.DataFrame", results: Path = RESULTS
) -> None:
    """Stop unless an experiment's full model, fitted again, scores as its committed results say.

    An experiment compared with an earlier one must use the earlier one's data
    and the same unfinished month left out (dataset.load). If the files in
    data/raw/ or the month changed, the earlier model's months, hits and ICs
    change too, and the comparison would not be with the recorded experiment.
    """
    recorded = pd.read_csv(results / f"{experiment.lower()}_scores.csv", header=[0, 1], index_col=0)
    same_months = list(recorded.index.astype(str)) == [str(month) for month in scores.index]
    same_values = same_months and all(
        np.allclose(
            recorded[("full", column)].to_numpy(dtype=float),
            scores[column],
            rtol=0,
            atol=1e-12,
            equal_nan=True,
        )
        for column in ("hit", "ic")
    )
    if not same_values:
        raise RuntimeError(
            f"{experiment}'s model, fitted again, no longer scores as results/"
            f"{experiment.lower()}_scores.csv says: the data or the month has changed."
        )


def without_nan(value: Any) -> Any:
    """The value with every NaN replaced by None, so the file is strict JSON (null, not NaN)."""
    if isinstance(value, float) and math.isnan(value):
        return None
    if isinstance(value, dict):
        return {key: without_nan(item) for key, item in value.items()}
    if isinstance(value, list):
        return [without_nan(item) for item in value]
    return value


def comparison(
    returns: "pd.DataFrame",
    money: "pd.DataFrame",
    experiment: str,
    full: "pd.DataFrame",
    scores: dict[str, "pd.DataFrame"],
    other_full: "pd.DataFrame",
    other_scores: "pd.DataFrame",
) -> dict[str, object]:
    """What an experiment adds to its summary when it is compared with an earlier one (E002).

    `other_full` and `other_scores` are the earlier experiment's full model,
    fitted again in the same run on the same data, and its scores. The blocks,
    as E002's entry asks for them:
    - compared_with: verdict (c)'s input, the IC difference on the months both
      score; how many of those months the two models rank differently, or pick a
      different best; the difference counted by calendar years, because the
      monthly differences are not independent; and whether Bitcoin's predictions
      came out the same (they should: its data starts after both start months);
    - <this>_on_<other>_months and new_months: this experiment's methods on the
      months both score, and on the months only this experiment scores;
    - calendar_years: the yearly count, for this experiment, for it on the shared
      months, and for the other experiment;
    - class_averages: each class's training rows and average relative return in
      the fit for the first shared month, in both experiments;
    - training_rows_at_first_prediction: rows per class at this experiment's first
      prediction, to catch months dropped silently;
    - liquidity_spread: see liquidity_spread().
    """
    setup = EXPERIMENTS[experiment]
    other = str(setup.compare_with)
    other_start = EXPERIMENTS[other].start
    mine = scores["full"].index
    shared = mine.intersection(other_scores.index)
    new = mine.difference(other_scores.index)

    # Row m of the scores is the month predicted; the prediction was made at m - 1.
    different_ranking = sum(
        not full.loc[month - 1].dropna().rank().equals(other_full.loc[month - 1].dropna().rank())
        for month in shared
    )
    best, other_best = (s.loc[shared, "predicted_best"] for s in (scores["full"], other_scores))
    difference = scores["full"].loc[shared, "ic"] - other_scores.loc[shared, "ic"]

    bitcoin, other_bitcoin = full["bitcoin"].dropna(), other_full["bitcoin"].dropna()
    same_months = bitcoin.index.equals(other_bitcoin.index)
    largest = float((bitcoin - other_bitcoin).abs().max()) if same_months else math.nan
    first_shared_decision = shared.min() - 1
    first_decision = full.index.min()
    at_first = model.training_at(returns, money, first_decision, setup.start)
    return {
        "compared_with": {
            "experiment": other,
            "scored_months": span(shared),
            "ic_difference": ic_difference(scores["full"], other_scores),
            "months_with_a_different_ranking": int(different_ranking),
            "months_with_a_different_best": int((best != other_best).sum()),
            "ic_difference_by_calendar_year": calendar_years(pd.DataFrame({"ic": difference})),
            "bitcoin_months_match": same_months,
            "bitcoin_largest_difference": largest,
        },
        f"{experiment.lower()}_on_{other.lower()}_months": part(scores, shared),
        "new_months": part(scores, new),
        "calendar_years": {
            experiment: calendar_years(scores["full"]),
            f"{experiment} on {other}'s months": calendar_years(scores["full"].loc[shared]),
            other: calendar_years(other_scores),
        },
        "class_averages": {
            "made_at_end_of": str(first_shared_decision),
            experiment: model.training_at(returns, money, first_shared_decision, setup.start),
            other: model.training_at(returns, money, first_shared_decision, other_start),
        },
        "training_rows_at_first_prediction": {
            "made_at_end_of": str(first_decision),
            "rows": {asset: int(values["rows"]) for asset, values in at_first.items()},
        },
        "liquidity_spread": liquidity_spread(money, setup.start),
    }


def latest(predictions: "pd.DataFrame") -> dict[str, object]:
    """The newest complete prediction: relative returns, their ranking and the suggested shares.

    Complete means every asset class has a prediction. The newest months often
    lack one class because its data is published later (the equity file ends a
    month or two before the others), and a ranking without it would mislead.
    """
    complete = predictions.dropna()
    if complete.empty:
        complete = predictions
    row = complete.iloc[-1].dropna()
    decision_month = complete.index[-1]
    shares = model.tilt(row)
    return {
        "made_at_end_of": str(decision_month),
        "predicts": str(decision_month + 1),
        "predicted_relative_return": {asset: round(float(v), 5) for asset, v in row.items()},
        "ranking": [str(asset) for asset in row.sort_values(ascending=False).index],
        "suggested_shares": {asset: round(float(v), 3) for asset, v in shares.items()},
        "note": "Output of a model built for a university course. Not investment advice.",
    }


def method_lines(methods: dict[str, Any], adds: dict[str, Any]) -> list[str]:
    """A table of each method's measures, and the liquidity difference under it."""
    lines = [f"{'method':<12}{'months':>8}{'hit rate':>10}{'chance':>9}{'mean IC':>10}{'t':>7}"]
    for name, m in methods.items():
        lines.append(
            f"{name:<12}{m['months']:>8}{m['hit_rate']:>10.3f}{m['chance']:>9.3f}"
            f"{m['mean_ic']:>10.3f}{m['ic_t']:>7.2f}"
        )
    difference = (
        f"IC(full) - IC(trend only): mean {adds['mean_ic_difference']:.3f}, "
        f"t {adds['t']:.2f}, over {adds['months']} months"
    )
    return [*lines, "", difference]


def comparison_lines(summary: dict[str, Any]) -> list[str]:
    """The blocks comparison() adds, as readable text."""
    compared = summary["compared_with"]
    me, other = summary["experiment"], compared["experiment"]
    difference, by_year = compared["ic_difference"], compared["ic_difference_by_calendar_year"]
    lines = []
    blocks = {
        f"{me.lower()}_on_{other.lower()}_months": f"{me}'s methods on {other}'s months",
        "new_months": f"{me}'s methods on the months only {me} scores",
    }
    for key, title in blocks.items():
        block = summary[key]
        lines += ["", f"{title}, {block['scored_months']}:"]
        lines += method_lines(block["methods"], block["liquidity_adds"])
    verdict_c = (
        f"IC({me} full) - IC({other} full), {compared['scored_months']}: mean "
        f"{difference['mean_ic_difference']:.3f}, t {difference['t']:.2f}, "
        f"over {difference['months']} months"
    )
    differ = (
        f"  ranked differently in {compared['months_with_a_different_ranking']} months, "
        f"a different best in {compared['months_with_a_different_best']}; by calendar year: "
        f"{by_year['positive']} of {by_year['years']} positive, {by_year['zero']} zero, "
        f"t {by_year['t']:.2f}"
    )
    bitcoin = (
        f"Bitcoin: same months {compared['bitcoin_months_match']}, largest difference "
        f"{compared['bitcoin_largest_difference']}"
    )
    lines += ["", verdict_c, differ, bitcoin, ""]
    lines.append("Calendar years (each year's mean IC as one observation):")
    for name, years in summary["calendar_years"].items():
        lines.append(
            f"  {name:<22} {years['positive']} of {years['years']} positive, "
            f"{years['zero']} zero, t {years['t']:.2f}"
        )
    averages = summary["class_averages"]
    lines += [
        "",
        f"Training rows and average relative return, fit made at end of {averages['made_at_end_of']}:",
    ]
    for name in (summary["experiment"], other):
        parts = ", ".join(
            f"{asset} {int(v['rows'])} rows {v['average']:+.4f}"
            for asset, v in averages[name].items()
        )
        lines.append(f"  {name}: {parts}")
    rows = summary["training_rows_at_first_prediction"]
    lines.append(
        f"Training rows at the first prediction (end of {rows['made_at_end_of']}): {rows['rows']}"
    )
    lines += ["", "Spread of the liquidity inputs (standard deviation):"]
    for column, values in summary["liquidity_spread"].items():
        lines.append("  " + column + ": " + ", ".join(f"{k} {v:.4f}" for k, v in values.items()))
    return lines


def report(summary: dict[str, Any]) -> str:
    """The summary as readable text."""
    lines = [f"{summary['experiment']}, scored months {summary['scored_months']}", ""]
    lines += method_lines(summary["methods"], summary["liquidity_adds"])
    per_asset = summary["ic_per_asset_class"]
    assets = ", ".join(f"{asset} {value:.2f}" for asset, value in per_asset.items())
    lines += ["", f"IC per asset class (secondary): {assets}", ""]
    lines.append("Holding (secondary, not tradable as such):")
    for name, p in summary["holding"].items():
        lines.append(
            f"  {name:<15} mean {p['mean']:.3f}  volatility {p['volatility']:.3f}  "
            f"Sharpe {p['sharpe']:.2f}  max drawdown {p['max_drawdown']:.3f}"
        )
    if "compared_with" in summary:
        lines += comparison_lines(summary)
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run an experiment of knowledge/experiments.md.")
    parser.add_argument("--refresh", action="store_true", help="download every series again")
    parser.add_argument(
        "--experiment", choices=list(EXPERIMENTS), default=MODEL_OF_RECORD, help="default: E001"
    )
    arguments = parser.parse_args()
    print(report(run(arguments.refresh, arguments.experiment)))


if __name__ == "__main__":
    main()
