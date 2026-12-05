"""Runs experiment E001 (knowledge/experiments.md) and writes its results.

    uv run python -m following_money.run             use the files in data/raw/
    uv run python -m following_money.run --refresh   download every series again

It runs the full model, the model without liquidity and the momentum baseline,
prints their measures, and writes three files to results/:

- e001_summary.json   the measures of each method and the inputs of the verdict
- e001_scores.csv     per predicted month: hit and rank correlation of each method
- latest_prediction.json  the newest prediction, its ranking and the suggested
                      shares, for the briefing (decision 0032)

No downloaded data values are written, only the model's outputs and measures.
"""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

import pandas as pd

from following_money import dataset, evaluate, model

RESULTS = Path(__file__).resolve().parent.parent / "results"


def run(refresh: bool = False) -> dict[str, object]:
    """Run E001 and return its summary (also written to results/)."""
    returns, money, risk_free = dataset.load(refresh)
    full = model.walk_forward(returns, money, with_liquidity=True)
    trend_only = model.walk_forward(returns, money, with_liquidity=False)
    # The baseline ranks the same classes as the full model, in the same months.
    momentum = model.momentum(returns).reindex(full.index).where(full.notna())

    methods = {"full": full, "trend_only": trend_only, "momentum": momentum}
    scores = {name: evaluate.score(predictions, returns) for name, predictions in methods.items()}
    common = scores["full"].index.intersection(scores["trend_only"].index)
    ic_difference = scores["full"].loc[common, "ic"] - scores["trend_only"].loc[common, "ic"]
    holding = evaluate.holding_returns(full, returns)

    summary: dict[str, object] = {
        "experiment": "E001",
        "scored_months": f"{scores['full'].index.min()} to {scores['full'].index.max()}",
        "methods": {name: asdict(evaluate.summarise(s)) for name, s in scores.items()},
        "liquidity_adds": {
            "months": len(ic_difference.dropna()),
            "mean_ic_difference": float(ic_difference.mean()),
            "t": evaluate.t_statistic(ic_difference),
        },
        "ic_per_asset_class": evaluate.asset_correlations(full, returns),
        "holding": {
            column: evaluate.performance(holding[column], risk_free) for column in holding.columns
        },
        "last_month_with_data": {
            asset: str(returns[asset].dropna().index.max()) for asset in dataset.ASSETS
        },
    }

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "e001_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    table = pd.concat({name: s for name, s in scores.items()}, axis=1)
    table.to_csv(RESULTS / "e001_scores.csv", index_label="predicted_month")
    (RESULTS / "latest_prediction.json").write_text(json.dumps(latest(full), indent=2) + "\n")
    return summary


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


def report(summary: dict[str, object]) -> str:
    """The summary as readable text."""
    lines = [f"E001, scored months {summary['scored_months']}", ""]
    methods = summary["methods"]
    assert isinstance(methods, dict)
    lines.append(f"{'method':<12}{'months':>8}{'hit rate':>10}{'chance':>9}{'mean IC':>10}{'t':>7}")
    for name, m in methods.items():
        lines.append(
            f"{name:<12}{m['months']:>8}{m['hit_rate']:>10.3f}{m['chance']:>9.3f}"
            f"{m['mean_ic']:>10.3f}{m['ic_t']:>7.2f}"
        )
    adds = summary["liquidity_adds"]
    per_asset = summary["ic_per_asset_class"]
    assert isinstance(adds, dict) and isinstance(per_asset, dict)
    difference = (
        f"IC(full) - IC(trend only): mean {adds['mean_ic_difference']:.3f}, "
        f"t {adds['t']:.2f}, over {adds['months']} months"
    )
    assets = ", ".join(f"{asset} {value:.2f}" for asset, value in per_asset.items())
    lines += ["", difference, "", f"IC per asset class (secondary): {assets}", ""]
    lines.append("Holding (secondary, not tradable as such):")
    holding = summary["holding"]
    assert isinstance(holding, dict)
    for name, p in holding.items():
        lines.append(
            f"  {name:<15} mean {p['mean']:.3f}  volatility {p['volatility']:.3f}  "
            f"Sharpe {p['sharpe']:.2f}  max drawdown {p['max_drawdown']:.3f}"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run experiment E001.")
    parser.add_argument("--refresh", action="store_true", help="download every series again")
    arguments = parser.parse_args()
    print(report(run(arguments.refresh)))


if __name__ == "__main__":
    main()
