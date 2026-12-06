"""A pretrained forecaster (Chronos-3) used zero-shot on each asset class's own history (E003).

Experiment E003 (knowledge/experiments.md) asks whether a neural network that
someone else trained on many time series ranks the asset classes for next
month better than E001's ridge and the simple rule. It is used as it is: no
training on our data.

walk_forward_pretrained() mirrors model.walk_forward(): row t holds the
forecasts made at the end of month t for month t+1, from data known then. It
takes the forecaster as a parameter, so the tests can pass stand-ins
(last_value, context_mean) and need neither torch nor the network.
chronos_forecaster() makes the real one; it needs the optional dependency
group "neural" (uv run --group neural ...), which continuous integration does
not install.

At decision month t each class's context is its monthly log returns from
CONTEXT_START up to its last known month (t, or t - 2 for real estate,
model.KNOWN_LAG), and, with liquidity, E001's five liquidity inputs for the
same months as past-only covariates. The forecast step read is 1 + KNOWN_LAG,
which is month t+1 for every class.
"""

from collections.abc import Callable

import numpy as np
import pandas as pd

from following_money import dataset, model

# The first month of every context: the ridge's first return is the 12-month
# trend at its first target month, 2008-01, which reaches back to 2007-01. Both
# Chronos runs start here, so a difference against the ridge does not come from
# extra years of history (the Marquee's objection O3 on the plan).
CONTEXT_START = pd.Period("2007-01", freq="M")

# Steps forecast: enough to reach month t+1 for the class known with the longest delay.
HORIZON = 1 + max(model.KNOWN_LAG.values())

# The model's training cutoff (model card: "The model has seen no data after
# 2025-01-15"). Months predicted from 2025-02 on fall outside its training period.
TRAINING_CUTOFF = pd.Period("2025-01", freq="M")

MODEL_ID = "amazon/chronos-3-base"
REVISION = "82143e8cca0640097599f53020829e66423e1f20"

# A forecaster takes the contexts as one long table (columns item_id,
# timestamp, target and any covariates) and returns the median forecast: one
# row per item_id, one column per step 1..HORIZON.
Forecaster = Callable[["pd.DataFrame"], "pd.DataFrame"]


def item_id(asset: str, month: "pd.Period") -> str:
    """The name of one context: asset class and decision month, such as "gold|2013-02"."""
    return f"{asset}|{month}"


def contexts(
    returns: "pd.DataFrame",
    money: "pd.DataFrame",
    decisions: dict["pd.Period", list[str]],
    with_liquidity: bool,
) -> "pd.DataFrame":
    """The long table of contexts: one series per (asset class, decision month).

    `decisions` maps each decision month to the classes forecast in it. Each
    series holds the class's log returns from CONTEXT_START (or its first month)
    to its last known month; months with a missing value inside are left out
    by dropping the rows, which never happens in the downloaded data. With
    liquidity, the five inputs of model.liquidity_inputs are added as columns
    for the same months.
    """
    logs = dataset.log_returns(returns)
    liquidity = model.liquidity_inputs(money)
    parts = []
    for month, assets in decisions.items():
        for asset in assets:
            last = month - model.KNOWN_LAG[asset]
            series = logs[asset]
            months = pd.PeriodIndex(series.index)
            known = series[(months >= CONTEXT_START) & (months <= last)].dropna()
            part = pd.DataFrame(
                {
                    "item_id": item_id(asset, month),
                    "timestamp": pd.PeriodIndex(known.index).to_timestamp(),
                    "target": known.to_numpy(dtype=float),
                }
            )
            if with_liquidity:
                inputs = liquidity.reindex(pd.PeriodIndex(known.index))
                for column in inputs.columns:
                    part[str(column)] = inputs[column].to_numpy(dtype=float)
            parts.append(part)
    return pd.concat(parts, ignore_index=True)


def walk_forward_pretrained(
    returns: "pd.DataFrame",
    money: "pd.DataFrame",
    decisions: dict["pd.Period", list[str]],
    forecaster: Forecaster,
    with_liquidity: bool,
) -> "pd.DataFrame":
    """The forecast log return of each class for month t+1, in row t (like model.walk_forward).

    All contexts go to the forecaster in one call. For each class the step
    1 + KNOWN_LAG is read, the one that lands on month t+1.
    """
    table = contexts(returns, money, decisions, with_liquidity)
    medians = forecaster(table).to_dict(orient="index")
    months = sorted(decisions)
    values = np.full((len(months), len(dataset.ASSETS)), np.nan)
    for row, month in enumerate(months):
        for column, asset in enumerate(dataset.ASSETS):
            if asset in decisions[month]:
                step = 1 + model.KNOWN_LAG[asset]
                values[row, column] = float(medians[item_id(asset, month)][step])
    return pd.DataFrame(values, index=pd.PeriodIndex(months), columns=dataset.ASSETS)


def decisions_of(predictions: "pd.DataFrame") -> dict["pd.Period", list[str]]:
    """The decision months and classes a table of predictions has values for (E001's ridge)."""
    known = predictions[dataset.ASSETS].notna().to_numpy()
    return {
        month: [asset for asset, has in zip(dataset.ASSETS, row, strict=True) if has]
        for month, row in zip(pd.PeriodIndex(predictions.index), known, strict=True)
    }


def last_value(table: "pd.DataFrame") -> "pd.DataFrame":
    """A stand-in forecaster: every step is the context's last value (gives momentum's ranking)."""
    last = table.groupby("item_id")["target"].last()
    return pd.DataFrame({step: last for step in range(1, HORIZON + 1)})


def context_mean(table: "pd.DataFrame") -> "pd.DataFrame":
    """A stand-in forecaster: every step is the mean of the context (E003's "context mean")."""
    mean = table.groupby("item_id")["target"].mean()
    return pd.DataFrame({step: mean for step in range(1, HORIZON + 1)})


def check_steps(table: "pd.DataFrame", out: "pd.DataFrame") -> None:
    """Stop unless step s of every forecast is the s-th month after its context's last month.

    `table` is what the model was given, `out` what predict_df returned, with a
    "step" column added. This makes the step read by walk_forward_pretrained a
    checked fact for the real model, not only for the stand-ins in the tests.
    """
    last = table.groupby("item_id")["timestamp"].max()
    months_after = (
        pd.PeriodIndex(pd.DatetimeIndex(out["timestamp"]), freq="M").asi8
        - pd.PeriodIndex(pd.DatetimeIndex(last.reindex(out["item_id"])), freq="M").asi8
    )
    if not np.array_equal(months_after, out["step"].to_numpy()):
        raise RuntimeError("Chronos-3's forecast months do not follow its contexts as expected.")


def chronos_forecaster(
    model_id: str = MODEL_ID, revision: str = REVISION, device: str = "cpu"
) -> Forecaster:
    """The real forecaster: Chronos-3's median, with the settings fixed in E003's entry.

    Loads the weights at the pinned commit (downloaded once into the Hugging
    Face cache). cross_learning=False forecasts each series on its own, so a
    forecast does not depend on the other series in the batch. Every other
    argument of predict_df keeps its default, as the entry says.
    """
    from chronos import Chronos3Pipeline  # the optional group "neural"

    pipeline = Chronos3Pipeline.from_pretrained(model_id, revision=revision, device_map=device)

    def forecast(table: "pd.DataFrame") -> "pd.DataFrame":
        out = pipeline.predict_df(
            table,
            id_column="item_id",
            timestamp_column="timestamp",
            target="target",
            prediction_length=HORIZON,
            quantile_levels=[0.5],
            cross_learning=False,
            freq="MS",
        )
        out["step"] = out.groupby("item_id")["timestamp"].rank(method="first").astype(int)
        check_steps(table, out)
        wide = out.pivot(index="item_id", columns="step", values="predictions")
        return pd.DataFrame(wide)

    return forecast
