"""The measures of experiment E001: how well predictions rank the asset classes.

Every function takes predictions made at the end of month t (row t) and the
returns actually realised in month t+1, and compares them only across the asset
classes that have both.
"""

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

# A month is scored only when at least this many asset classes can be compared.
MIN_CLASSES = 3


def rank_correlation(a: "np.ndarray", b: "np.ndarray") -> float:
    """Spearman's rank correlation: 1 if a and b put the classes in the same order, -1 if reversed.

    Ties share their average rank. Missing (NaN) if either side has no spread.
    """
    ranks_a = pd.Series(a).rank().to_numpy(dtype=float)
    ranks_b = pd.Series(b).rank().to_numpy(dtype=float)
    if ranks_a.std() == 0 or ranks_b.std() == 0:
        return math.nan
    return float(np.corrcoef(ranks_a, ranks_b)[0, 1])


def compared(
    predictions: "pd.DataFrame", realised: "pd.DataFrame", month: "pd.Period"
) -> "pd.DataFrame | None":
    """The predicted and realised returns of one month, side by side, or None if it cannot be scored.

    Every class predicted that month must have a realised return; otherwise the
    month is not scored yet (E001: "every predicted month in which all
    taking-part classes have a realised return"). At least MIN_CLASSES are needed.
    """
    predicted = predictions.loc[[month]].iloc[0].dropna()
    actual = realised.loc[[month]].iloc[0].reindex(predicted.index)
    if len(predicted) < MIN_CLASSES or bool(actual.isna().any()):
        return None
    return pd.DataFrame({"predicted": predicted, "actual": actual})


def score(predictions: "pd.DataFrame", returns: "pd.DataFrame") -> "pd.DataFrame":
    """For each predicted month, whether the predicted best was the best, and the rank correlation.

    Row t of predictions is scored against the returns of month t+1 (see
    compared() for which months count). The result is indexed by the predicted
    month (t+1), with columns hit (1 or 0), ic (the rank correlation), classes
    (how many were compared), and the names of the predicted and the actual best class.
    """
    realised = returns.shift(-1)  # row t: the returns of month t+1
    rows = {}
    for month in predictions.index:
        both = compared(predictions, realised, month)
        if both is None:
            continue
        hit = both["predicted"].idxmax() == both["actual"].idxmax()
        ic = rank_correlation(both["predicted"].to_numpy(), both["actual"].to_numpy())
        rows[month + 1] = {
            "hit": float(hit),
            "ic": ic,
            "classes": float(len(both)),
            "predicted_best": str(both["predicted"].idxmax()),
            "actual_best": str(both["actual"].idxmax()),
        }
    columns = ["hit", "ic", "classes", "predicted_best", "actual_best"]
    return pd.DataFrame.from_dict(rows, orient="index", columns=columns)


def t_statistic(values: "pd.Series[float]") -> float:
    """Mean divided by its standard error: how many standard errors the mean is from zero."""
    values = values.dropna()
    if len(values) < 2 or values.std() == 0:
        return math.nan
    return float(values.mean() / (values.std() / math.sqrt(len(values))))


@dataclass
class Summary:
    """The headline measures of one method over the scored months."""

    months: int
    hit_rate: float
    chance: float
    mean_ic: float
    ic_t: float


def summarise(scores: "pd.DataFrame") -> Summary:
    """Hit rate, the hit rate expected by chance (the mean of 1 / classes), and the mean rank correlation."""
    return Summary(
        months=len(scores),
        hit_rate=float(scores["hit"].mean()),
        chance=float((1 / scores["classes"]).mean()),
        mean_ic=float(scores["ic"].mean()),
        ic_t=t_statistic(scores["ic"]),
    )


def asset_correlations(predictions: "pd.DataFrame", returns: "pd.DataFrame") -> dict[str, float]:
    """For each asset class, the rank correlation over time of its predicted and realised relative return.

    The realised relative return is the class's return in month t+1 minus the
    average of the classes predicted at t. Only the months score() counts are
    used. A secondary measure: it shows which classes the model gets right, not
    whether it ranks them well each month.
    """
    realised = returns.shift(-1)
    predicted_rows, relative_rows = {}, {}
    for month in predictions.index:
        both = compared(predictions, realised, month)
        if both is not None:
            predicted_rows[month] = both["predicted"]
            relative_rows[month] = both["actual"] - both["actual"].mean()
    predicted = pd.DataFrame(predicted_rows).T
    relative = pd.DataFrame(relative_rows).T
    result = {}
    for asset in predicted.columns:
        both = pd.DataFrame({"p": predicted[asset], "a": relative[asset]}).dropna()
        if len(both) >= 12:
            result[str(asset)] = rank_correlation(both["p"].to_numpy(), both["a"].to_numpy())
    return result


def holding_returns(predictions: "pd.DataFrame", returns: "pd.DataFrame") -> "pd.DataFrame":
    """Monthly returns of holding the predicted best class, and of holding all compared classes equally.

    Indexed by the month the return was earned (t+1). The same months count as
    in score().
    """
    realised = returns.shift(-1)
    rows = {}
    for month in predictions.index:
        both = compared(predictions, realised, month)
        if both is None:
            continue
        best = both["predicted"].idxmax()
        rows[month + 1] = {
            "predicted_best": float(both["actual"].to_dict()[best]),
            "equal_weight": float(both["actual"].mean()),
        }
    return pd.DataFrame.from_dict(rows, orient="index", columns=["predicted_best", "equal_weight"])


def performance(monthly: "pd.Series[float]", risk_free: "pd.Series[float]") -> dict[str, float]:
    """Annualised mean and volatility, Sharpe ratio over the risk-free rate, and the worst fall.

    - mean: 12 x the mean monthly return;
    - volatility: sqrt(12) x the standard deviation of monthly returns;
    - sharpe: the same two for returns minus the risk-free rate, divided;
    - max_drawdown: the largest fall from a previous high of the growth of 1, as a fraction.
    """
    monthly = monthly.dropna()
    excess = (monthly - risk_free.reindex(monthly.index)).dropna()
    growth = (1 + monthly).cumprod()
    drawdown = 1 - growth / growth.cummax()
    return {
        "mean": float(12 * monthly.mean()),
        "volatility": float(math.sqrt(12) * monthly.std()),
        "sharpe": float(math.sqrt(12) * excess.mean() / excess.std()),
        "max_drawdown": float(drawdown.max()),
    }
