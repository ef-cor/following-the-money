"""Monthly asset returns and liquidity figures, built from the series of decision 0034.

Everything is indexed by month (a pandas PeriodIndex with frequency "M"), so that
series published daily, weekly and monthly line up on the same rows.
"""

import numpy as np
import pandas as pd

from following_money import sources

ASSETS = ["equities", "bonds", "gold", "commodities", "bitcoin", "real_estate"]

# Change in a 10-year bond's price for a one-point change in its yield, roughly.
# It is the modified duration of a 10-year bond priced at par with half-yearly
# coupons, (1 / y) * (1 - (1 + y / 2) ** -20): 9.0 at a yield of 2%, 8.6 at 3% and
# 8.2 at 4%, the range seen since 2008 (decision 0034). Computed here, not quoted.
# A larger value makes bond returns swing more with yields.
BOND_DURATION = 8.5


def month_end(series: "pd.Series[float]") -> "pd.Series[float]":
    """The last value in each month, indexed by month. Missing values are skipped."""
    index = pd.DatetimeIndex(series.index)
    monthly = series.groupby(index.to_period("M")).last()
    return monthly.astype(float)


def bond_returns(yield_percent: "pd.Series[float]") -> "pd.Series[float]":
    """Approximate monthly return of a 10-year bond from its month-end yield, in percent.

    A month earns last month's yield for one month (yield / 12), and loses
    BOND_DURATION times the rise in the yield (or gains it if the yield fell).
    """
    y = yield_percent / 100
    return y.shift(1) / 12 - BOND_DURATION * y.diff()


def asset_returns(
    equities_percent: "pd.Series[float]",
    bond_yield_percent: "pd.Series[float]",
    gold_average: "pd.Series[float]",
    commodities_average: "pd.Series[float]",
    bitcoin_month_end: "pd.Series[float]",
    house_price_index: "pd.Series[float]",
) -> "pd.DataFrame":
    """One simple monthly return per asset class (0.01 is 1 per cent), from monthly inputs.

    Equities come as a return in percent already. The others are levels: a
    return is the change from the month before. Months before an asset class's
    data starts are missing, as Bitcoin's are before 2015.
    """
    table = pd.DataFrame(
        {
            "equities": equities_percent / 100,
            "bonds": bond_returns(bond_yield_percent),
            "gold": gold_average.pct_change(fill_method=None),
            "commodities": commodities_average.pct_change(fill_method=None),
            "bitcoin": bitcoin_month_end.pct_change(fill_method=None),
            "real_estate": house_price_index.pct_change(fill_method=None),
        }
    )
    return complete_months(table)[ASSETS]


def liquidity(
    fed_millions_usd: "pd.Series[float]",
    ecb_millions_eur: "pd.Series[float]",
    boj_100_millions_yen: "pd.Series[float]",
    usd_per_eur: "pd.Series[float]",
    yen_per_usd: "pd.Series[float]",
    m2_billions_usd: "pd.Series[float]",
    fed_funds_percent: "pd.Series[float]",
) -> "pd.DataFrame":
    """The three central banks' balance sheets in billions of US dollars, and money and rates.

    All inputs are monthly (one value per month). Columns:
    - total: Fed + ECB + Bank of Japan, in billions of US dollars;
    - fed_share: the Federal Reserve's part of that total (0 to 1);
    - m2: US money stock M2, in billions of US dollars;
    - fed_funds: the federal funds rate, in percent;
    - fed, ecb, boj: each central bank's balance sheet, in billions of US dollars;
    - ecb_eur, boj_jpy: the ECB's in billions of euros and the Bank of Japan's in
      billions of yen, free of exchange-rate moves.
    The model uses none of the last five; the briefing reports them (decision 0043).
    """
    fed = fed_millions_usd / 1000
    ecb = ecb_millions_eur * usd_per_eur / 1000
    # 100 million yen is 10^8 yen; divided by yen per dollar gives dollars; / 10^9 gives billions.
    boj = boj_100_millions_yen * 0.1 / yen_per_usd
    total = fed + ecb + boj
    table = pd.DataFrame(
        {
            "total": total,
            "fed_share": fed / total,
            "m2": m2_billions_usd,
            "fed_funds": fed_funds_percent,
            "fed": fed,
            "ecb": ecb,
            "boj": boj,
            "ecb_eur": ecb_millions_eur / 1000,
            "boj_jpy": boj_100_millions_yen * 0.1,
        }
    )
    return complete_months(table)


def complete_months(table: "pd.DataFrame") -> "pd.DataFrame":
    """Fill in any month missing between the first and the last, as an empty row.

    Shifting by one row must always mean shifting by one month.
    """
    index = pd.PeriodIndex(table.index)
    months = pd.period_range(index.min(), index.max(), freq="M")
    return table.reindex(months)


def load(refresh: bool = False) -> tuple["pd.DataFrame", "pd.DataFrame", "pd.Series[float]"]:
    """Download (or read from data/raw/) every series and build the monthly tables.

    Returns the asset returns, the liquidity figures, and the monthly risk-free
    rate (as a fraction, from the French data) used for the Sharpe ratio.
    The current month is left out of all three: it is not over, so its last
    value is not a month-end value.
    """
    french = sources.french_developed(refresh)
    world = sources.world_bank(refresh)
    returns = asset_returns(
        equities_percent=french["Mkt-RF"] + french["RF"],
        bond_yield_percent=month_end(sources.fred("DGS10", refresh)),
        gold_average=world["gold"],
        commodities_average=world["commodities"],
        bitcoin_month_end=month_end(sources.fred("CBBTCUSD", refresh)),
        house_price_index=month_end(sources.fred("HPIPONM226S", refresh)),
    )
    money = liquidity(
        fed_millions_usd=month_end(sources.fred("WALCL", refresh)),
        ecb_millions_eur=month_end(sources.fred("ECBASSETSW", refresh)),
        boj_100_millions_yen=month_end(sources.fred("JPNASSETS", refresh)),
        usd_per_eur=month_end(sources.fred("DEXUSEU", refresh)),
        yen_per_usd=month_end(sources.fred("DEXJPUS", refresh)),
        m2_billions_usd=month_end(sources.fred("M2SL", refresh)),
        fed_funds_percent=month_end(sources.fred("FEDFUNDS", refresh)),
    )
    risk_free = (french["RF"] / 100).astype(float)
    this_month = pd.Timestamp.now().to_period("M")
    finished = [table[table.index < this_month] for table in (returns, money)]
    return finished[0], finished[1], risk_free[risk_free.index < this_month]


def log_returns(returns: "pd.DataFrame") -> "pd.DataFrame":
    """log(1 + r): monthly returns that can be added up over several months."""
    return pd.DataFrame(np.log1p(returns), index=returns.index, columns=returns.columns)
