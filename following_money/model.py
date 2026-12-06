"""The core model of decision 0035: one ridge regression per asset class.

At the end of each month t (the "decision month") the model predicts, for each
asset class, its return over month t+1 relative to the average of all asset
classes. Its inputs are the asset class's own recent trend and the state of
global liquidity, each used only from when it would have been published.

The month-by-month test (walk_forward) refits the models every month on the
months before, as if the model had been run live from its first prediction:
2013 when it learns from 2008 on (E001), 2009 when it learns from 2004 on (E002).
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from following_money.dataset import ASSETS, log_returns

# The first month whose return the model learns from (decision 0006: 2008). This
# is E001's start; walk_forward takes another one as `start` (E002: 2004-02).
START = pd.Period("2008-01", freq="M")

# How many months after a month ends its return is known. Gold and commodities
# are monthly averages, taken as known when the month ends. The house price
# index is published about two months late (knowledge/sources.md).
KNOWN_LAG = {"equities": 0, "bonds": 0, "gold": 0, "commodities": 0, "bitcoin": 0, "real_estate": 2}

# Liquidity figures are used one month late: central bank balance sheets and M2
# are published days to weeks after the month they describe.
LIQUIDITY_LAG = 1

# A month's relative returns are used for training only this many months after
# it ends, when every asset class's return for that month has been published.
TRAINING_LAG = max(KNOWN_LAG.values())

# The test starts when this many months can be learned from, and an asset class
# takes part once it has this many months of its own (Bitcoin joins late).
MIN_MONTHS = 60
MIN_ASSET_MONTHS = 36

# How strongly the ridge regression pulls its coefficients towards zero. With
# standardised inputs, 50 weighs about as much as 50 months of data. Larger
# values give more cautious predictions, closer to "no difference".
ALPHA = 50.0

TREND_INPUTS = ["trend_1", "trend_3", "trend_12"]
LIQUIDITY_INPUTS = ["liquidity_3", "liquidity_12", "fed_share_3", "m2_12", "fed_funds_3"]


def trend_inputs(returns: "pd.DataFrame", asset: str) -> "pd.DataFrame":
    """The asset class's own return over its last 1, 3 and 12 known months, at each decision month.

    The returns are summed as log(1 + r). For real estate the last known month
    is two months before the decision month (KNOWN_LAG).
    """
    known = log_returns(returns)[asset].shift(KNOWN_LAG[asset])
    return pd.DataFrame(
        {
            "trend_1": known,
            "trend_3": known.rolling(3).sum(),
            "trend_12": known.rolling(12).sum(),
        }
    )


def liquidity_inputs(money: "pd.DataFrame") -> "pd.DataFrame":
    """Changes in liquidity at each decision month, from figures LIQUIDITY_LAG months old.

    - liquidity_3, liquidity_12: log change of the three central banks' total
      balance sheet over 3 and 12 months;
    - fed_share_3: change in the Federal Reserve's share of that total over 3
      months, which says how the distribution of liquidity moved;
    - m2_12: log change of US M2 over 12 months;
    - fed_funds_3: change in the federal funds rate over 3 months, in points.
    """
    table = pd.DataFrame(
        {
            "liquidity_3": np.log(money["total"]).diff(3),
            "liquidity_12": np.log(money["total"]).diff(12),
            "fed_share_3": money["fed_share"].diff(3),
            "m2_12": np.log(money["m2"]).diff(12),
            "fed_funds_3": money["fed_funds"].diff(3),
        }
    )
    return table.shift(LIQUIDITY_LAG)


def relative_returns(returns: "pd.DataFrame") -> "pd.DataFrame":
    """Each asset class's return minus the average of all asset classes with a return that month."""
    return returns.sub(returns.mean(axis=1), axis=0)


def inputs(
    returns: "pd.DataFrame", money: "pd.DataFrame", asset: str, with_liquidity: bool
) -> "pd.DataFrame":
    """All inputs of one asset class's model, one row per decision month."""
    table = trend_inputs(returns, asset)
    if with_liquidity:
        table = table.join(liquidity_inputs(money), how="left")
    return table


@dataclass
class Ridge:
    """A fitted ridge regression: how to standardise the inputs, and the coefficients."""

    means: "np.ndarray"
    scales: "np.ndarray"
    coefficients: "np.ndarray"
    intercept: float


def fit_ridge(x: "np.ndarray", y: "np.ndarray", alpha: float = ALPHA) -> Ridge:
    """Fit y ≈ intercept + standardised(x) @ coefficients, with a penalty alpha on the coefficients.

    Each input is standardised (mean 0, standard deviation 1) on the training
    rows, so that alpha pulls on every coefficient equally. The intercept is the
    mean of y and is not pulled. The coefficients solve
    (X'X + alpha I) b = X'(y - mean of y).
    """
    means = x.mean(axis=0)
    scales = x.std(axis=0)
    scales[scales == 0] = 1.0  # an input that never changes cannot be scaled; leave it as it is
    standard = (x - means) / scales
    centred = y - y.mean()
    penalty = alpha * np.eye(x.shape[1])
    coefficients = np.linalg.solve(standard.T @ standard + penalty, standard.T @ centred)
    return Ridge(means, scales, coefficients, float(y.mean()))


def predict(model: Ridge, x: "np.ndarray") -> "np.ndarray":
    """Predictions of a fitted ridge regression for the rows of x."""
    standard = (x - model.means) / model.scales
    return np.asarray(model.intercept + standard @ model.coefficients, dtype=float)


def first_row(months: "pd.PeriodIndex", start: "pd.Period") -> int:
    """Row position of the first decision month, start - 1, whose target month is start.

    If start - 1 is before the table's first month, this is row 0.
    """
    ordinals = np.array([month.ordinal for month in months])
    return int(np.searchsorted(ordinals, (start - 1).ordinal))


def asset_arrays(
    returns: "pd.DataFrame", money: "pd.DataFrame", asset: str, with_liquidity: bool
) -> tuple["np.ndarray", "np.ndarray"]:
    """One asset class's inputs and targets as arrays, one row per month of the returns table.

    Row d of the inputs is what is known at the end of month d; row d of the
    targets is the class's relative return over month d+1.
    """
    months = pd.PeriodIndex(returns.index)
    x_all = inputs(returns, money, asset, with_liquidity).reindex(months).to_numpy(dtype=float)
    y_all = relative_returns(returns).shift(-1)[asset].to_numpy(dtype=float)
    return x_all, y_all


def training_window(
    x_all: "np.ndarray", y_all: "np.ndarray", i: int, first: int
) -> tuple["np.ndarray", "np.ndarray"] | None:
    """The rows a model for decision row i learns from, or None if it does not predict at row i.

    These are the rows from `first` to the last one whose target month is
    published at row i (TRAINING_LAG), without rows that miss an input or the
    target. None when fewer than MIN_MONTHS rows lie in that range, when an input
    is missing at row i itself, or when fewer than MIN_ASSET_MONTHS rows are usable.
    """
    last = i - TRAINING_LAG - 1  # the last row whose target month is published at i
    if last - first + 1 < MIN_MONTHS or np.isnan(x_all[i]).any():
        return None
    x, y = x_all[first : last + 1], y_all[first : last + 1]
    usable = ~np.isnan(x).any(axis=1) & ~np.isnan(y)
    if usable.sum() < MIN_ASSET_MONTHS:
        return None
    return x[usable], y[usable]


def walk_forward(
    returns: "pd.DataFrame",
    money: "pd.DataFrame",
    with_liquidity: bool,
    alpha: float = ALPHA,
    start: "pd.Period" = START,
) -> "pd.DataFrame":
    """Predicted relative returns, made month by month using only what was known then.

    Row t holds the predictions made at the end of month t for month t+1. A
    model for decision month t learns from the pairs (inputs at d, relative
    return of month d+1) whose month d+1 is `start` or later and at most
    t - TRAINING_LAG, so every return it learns from was published by then.
    An asset class with no prediction is missing from the row.

    `start` is the first target month the models learn from (E001: 2008-01,
    E002: 2004-02). An earlier start gives every model more months to learn
    from, and the first prediction comes earlier, MIN_MONTHS after it. Months
    before every input exists drop out as missing rows, so a start earlier
    than the data gives fewer usable rows than MIN_MONTHS suggests.

    The loop works on row positions: row i is month i of the returns table,
    whose months follow each other without gaps (dataset.complete_months).
    """
    months = pd.PeriodIndex(returns.index)
    first = first_row(months, start)
    predictions = np.full((len(months), len(ASSETS)), np.nan)

    for column, asset in enumerate(ASSETS):
        x_all, y_all = asset_arrays(returns, money, asset, with_liquidity)
        for i in range(len(months)):
            window = training_window(x_all, y_all, i, first)
            if window is None:
                continue
            model = fit_ridge(*window, alpha)
            predictions[i, column] = predict(model, x_all[i : i + 1])[0]
    return pd.DataFrame(predictions, index=months, columns=ASSETS).dropna(how="all")


def training_at(
    returns: "pd.DataFrame",
    money: "pd.DataFrame",
    decision: "pd.Period",
    start: "pd.Period" = START,
    with_liquidity: bool = True,
) -> dict[str, dict[str, float]]:
    """What each class's model learns from at one decision month: rows, and their average target.

    For each asset class that predicts at the end of `decision`: "rows", how many
    months it learns from, and "average", its mean relative return over those
    months. The average is the regression's intercept, which ridge does not
    shrink, so it is the part of a prediction that depends on the start
    month most directly (E002's check of its verdict (c)).
    """
    months = pd.PeriodIndex(returns.index)
    first = first_row(months, start)
    i = first_row(months, decision + 1)  # the row of the decision month itself
    result = {}
    for asset in ASSETS:
        window = training_window(*asset_arrays(returns, money, asset, with_liquidity), i, first)
        if window is not None:
            result[asset] = {"rows": float(len(window[1])), "average": float(window[1].mean())}
    return result


def momentum(returns: "pd.DataFrame") -> "pd.DataFrame":
    """The baseline "last month's best stays best": each class's last known 1-month return.

    Row t holds, for each asset class, its return in its last known month at the
    end of month t (month t, or t - 2 for real estate).
    """
    return pd.DataFrame({asset: trend_inputs(returns, asset)["trend_1"] for asset in ASSETS})


def tilt(predicted: "pd.Series[float]") -> "pd.Series[float]":
    """Where the money should flow: shares in proportion to positive predicted relative returns.

    Asset classes predicted to do worse than average get nothing. If none is
    predicted to do better than average, every class gets an equal share. The
    shares add up to 1. This is a model output for a course, not advice.
    """
    predicted = predicted.dropna()
    positive = predicted.clip(lower=0)
    if positive.sum() <= 0:
        return pd.Series(1 / len(predicted), index=predicted.index)
    return positive / positive.sum()
