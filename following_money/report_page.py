"""A web page that reports experiment E001 to business readers.

    uv run python -m following_money.report_page

It reads the three files E001 wrote to results/ and writes results/e001_report.html:
one self-contained HTML file (no scripts, no web fonts, nothing loaded from the
internet) that opens in any browser and prints with its bars.

The page reports E001 as recorded in knowledge/experiments.md, and nothing else.
Every figure comes from results/; the words are written for the recorded result.
If the results change, for example because E001 was run again on newer data,
check_recorded() refuses to build the page: a new run is a new experiment entry,
not a quiet change to a page labelled E001. The tests pin the page's figures to
the reviewed E001 entry, which is why the page needs no review of its own
(decision 0028).

The module is called report_page, not report, because run.py already has a
function named report() that prints the summary.
"""

import html
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

RESULTS = Path(__file__).resolve().parent.parent / "results"
PAGE = "e001_report.html"

# What knowledge/experiments.md recorded for E001. The page's words are written
# for this result; check_recorded() compares the files with it before building.
RECORDED = {"scored_months": "2013-03 to 2026-09", "a": "inconclusive", "b": "not supported"}

# The bar E001 set before its run: t at or above this counts as clear.
T_BAR = 2.0
# Below this t, E001 counts a result as no support.
T_NONE = 1.0

# The methods compared, as the page names them.
METHODS = {
    "full": "The model",
    "trend_only": "The model without liquidity",
    "momentum": "Simple rule: last month's best stays best",
}

# The asset classes, as the page names them, in the order of decision 0007.
CLASSES = {
    "equities": "Global equities",
    "bonds": "Government bonds",
    "gold": "Gold",
    "commodities": "Commodities",
    "bitcoin": "Bitcoin",
    "real_estate": "Real estate",
}


@dataclass(frozen=True)
class Results:
    """The three files E001 wrote."""

    summary: dict[str, Any]
    scores: "pd.DataFrame"  # one row per scored month; columns (method, measure)
    prediction: dict[str, Any]


def load(results_dir: Path = RESULTS) -> Results:
    """Read e001_summary.json, e001_scores.csv and latest_prediction.json from results_dir.

    The scores file has two header rows (method, then measure) and an index-label
    row, which header=[0, 1] with index_col=0 reads as such.
    """
    summary = json.loads((results_dir / "e001_summary.json").read_text(encoding="utf-8"))
    scores = pd.read_csv(results_dir / "e001_scores.csv", header=[0, 1], index_col=0)
    prediction = json.loads((results_dir / "latest_prediction.json").read_text(encoding="utf-8"))
    return Results(summary, scores, prediction)


def verdicts(summary: dict[str, Any]) -> dict[str, str]:
    """E001's verdicts (a) and (b), by the rules written before its run.

    (a) The model predicts relative performance: support if the mean IC > 0 with
    t >= 2.0 and the hit rate is above both chance and momentum; no support if the
    mean IC <= 0, t < 1.0 or the hit rate is not above chance; otherwise inconclusive.
    (b) Liquidity adds something: support if the mean IC difference > 0 with
    t >= 2.0; no support if it is <= 0 or t < 1.0; otherwise inconclusive.
    """
    full, momentum = summary["methods"]["full"], summary["methods"]["momentum"]
    if full["mean_ic"] <= 0 or full["ic_t"] < T_NONE or full["hit_rate"] <= full["chance"]:
        a = "not supported"
    elif full["ic_t"] >= T_BAR and full["hit_rate"] > momentum["hit_rate"]:
        a = "supported"
    else:
        a = "inconclusive"
    adds = summary["liquidity_adds"]
    if adds["mean_ic_difference"] <= 0 or adds["t"] < T_NONE:
        b = "not supported"
    elif adds["t"] >= T_BAR:
        b = "supported"
    else:
        b = "inconclusive"
    return {"a": a, "b": b}


def check_recorded(summary: dict[str, Any]) -> None:
    """Refuse to build when the results no longer say what E001 recorded.

    Checks the scored months and the verdicts, and the three comparisons the
    page's sentences state: the simple rule did as well or better than the model
    on both measures, and holding all classes equally had the better Sharpe ratio.
    Raises ValueError naming what changed.
    """
    found = {"scored_months": summary["scored_months"], **verdicts(summary)}
    changed = {key: value for key, value in found.items() if RECORDED[key] != value}
    full, momentum = summary["methods"]["full"], summary["methods"]["momentum"]
    holding = summary["holding"]
    if momentum["hit_rate"] < full["hit_rate"] or momentum["mean_ic"] < full["mean_ic"]:
        changed["simple rule"] = "no longer as good as the model on both measures"
    if holding["equal_weight"]["sharpe"] <= holding["predicted_best"]["sharpe"]:
        changed["holding"] = "equal weights no longer have the better Sharpe ratio"
    if changed:
        raise ValueError(
            f"results/ no longer match the recorded E001 ({changed}). A new run is a new "
            "experiment entry in knowledge/experiments.md; this page reports E001 only."
        )


def periods(scores: "pd.DataFrame") -> list[dict[str, Any]]:
    """Each method's hit rate and mean IC before and after Bitcoin joins.

    Bitcoin takes part once the model has 36 months of it, so months with 5
    classes are before and months with 6 are after. Each period also gets its
    first and last month, its number of months and chance (the mean of 1/classes).
    """
    rows = []
    classes = scores[("full", "classes")]
    for count in sorted(classes.unique()):
        part = scores[classes == count]
        row: dict[str, Any] = {
            "first": str(part.index[0]),
            "last": str(part.index[-1]),
            "months": len(part),
            "classes": int(count),
            "chance": float((1 / part[("full", "classes")]).mean()),
        }
        for method in METHODS:
            row[method] = {
                "hit_rate": float(part[(method, "hit")].mean()),
                "hits": int(part[(method, "hit")].sum()),
                "mean_ic": float(part[(method, "ic")].mean()),
            }
        rows.append(row)
    return rows


def yearly_ic(scores: "pd.DataFrame", method: str = "full") -> "pd.DataFrame":
    """A method's mean IC and number of scored months for each calendar year."""
    years = pd.Index([str(month)[:4] for month in scores.index], name="year")
    ic = scores[(method, "ic")]
    grouped = ic.groupby(years)
    return pd.DataFrame({"mean_ic": grouped.mean(), "months": grouped.size()})


def positive_years(years: "pd.DataFrame") -> tuple[int, list[str]]:
    """How many years of yearly_ic() have a positive mean IC, and which have exactly zero.

    The means are rounded to 10 decimals before they are compared with zero.
    Rank correlations of five or six classes are fractions such as 9/35, so a
    year can sum to exactly zero, and rounding error must not make it count as
    positive (E001's 2022, corrected on 2026-12-06). Only the count is rounded;
    the bars show the means as they are.
    """
    means = years["mean_ic"].round(10)
    return int((means > 0).sum()), [str(year) for year, value in means.items() if value == 0]


def picks(scores: "pd.DataFrame") -> dict[str, dict[str, int]]:
    """Since Bitcoin joined: how often the model picked each class, and how often it won.

    Counted over the months with all six classes. Returns, per class in the order
    of CLASSES, {"picked": months it was ranked first, "won": months it was best}.
    """
    six = scores[scores[("full", "classes")] == len(CLASSES)]
    picked = six[("full", "predicted_best")].value_counts()
    won = six[("full", "actual_best")].value_counts()
    return {
        name: {"picked": int(picked.get(name, 0)), "won": int(won.get(name, 0))} for name in CLASSES
    }


# ---------- drawing ----------


def bars(rows: list[tuple[str, float, str]], scale: float | None = None) -> str:
    """Horizontal bars as HTML, one per (label, value, text shown at the end).

    The width is the value's share of `scale` (by default the largest absolute
    value). If any value is negative, the bars start from a centre line and
    negative ones go left. Labels and texts are escaped.
    """
    largest = scale or max((abs(value) for _, value, _ in rows), default=1.0) or 1.0
    signed = any(value < 0 for _, value, _ in rows)
    lines = ['<div class="bars">']
    for label, value, shown in rows:
        share = min(abs(value) / largest, 1.0) * (50 if signed else 100)
        if signed:
            left = 50 - share if value < 0 else 50
            style = f"left:{left:.1f}%;width:{share:.1f}%"
        else:
            style = f"left:0;width:{share:.1f}%"
        kind = "neg" if value < 0 else "pos"
        centre = '<span class="centre"></span>' if signed else ""
        lines.append(
            f'<div class="bar-row"><span class="bar-label">{html.escape(label)}</span>'
            f'<span class="track">{centre}<span class="bar {kind}" style="{style}"></span></span>'
            f'<span class="bar-value">{html.escape(shown)}</span></div>'
        )
    lines.append("</div>")
    return "\n".join(lines)


def tile(title: str, value: str, note: str, kind: str = "") -> str:
    """One headline figure: a question or measure, its answer, and a line of explanation."""
    return (
        f'<div class="tile {kind}"><div class="tile-title">{html.escape(title)}</div>'
        f'<div class="tile-value">{html.escape(value)}</div>'
        f'<div class="tile-note">{html.escape(note)}</div></div>'
    )


def percent(value: float) -> str:
    """A share as a whole percentage, such as 0.276 -> "28%"."""
    return f"{value:.0%}"


def page(results: Results) -> str:
    """The whole page as HTML. Calls check_recorded() first."""
    summary, scores, prediction = results.summary, results.scores, results.prediction
    check_recorded(summary)
    full = summary["methods"]["full"]
    trend = summary["methods"]["trend_only"]
    momentum = summary["methods"]["momentum"]
    adds = summary["liquidity_adds"]
    months = full["months"]
    hits = round(full["hit_rate"] * months)
    momentum_hits = round(momentum["hit_rate"] * months)

    split = periods(scores)
    period_html = []
    for part in split:
        rows = [(METHODS[m], part[m]["hit_rate"], percent(part[m]["hit_rate"])) for m in METHODS]
        rows.append(("Picking at random (chance)", part["chance"], percent(part["chance"])))
        period_html.append(
            f"<h3>{part['first']} to {part['last']} · {part['months']} months · "
            f"{part['classes']} classes</h3>\n" + bars(rows, scale=0.5)
        )
    six = picks(scores)
    six_months = int(split[-1]["months"])
    pick_rows: list[tuple[str, float, str]] = []
    for name, label in CLASSES.items():
        pick_rows.append((f"{label}: picked", six[name]["picked"], str(six[name]["picked"])))
        pick_rows.append((f"{label}: was best", six[name]["won"], str(six[name]["won"])))
    years = yearly_ic(scores)
    positive, zero_years = positive_years(years)
    zero_text = f", and exactly zero in {', '.join(zero_years)}" if zero_years else ""
    year_rows = [
        (f"{year} ({int(row.months)} months)", float(row.mean_ic), f"{row.mean_ic:+.2f}")
        for year, row in years.iterrows()
    ]
    holding = summary["holding"]
    pick, equal = holding["predicted_best"], holding["equal_weight"]
    predicted = prediction["predicted_relative_return"]
    shares = prediction["suggested_shares"]
    ranking = [
        (CLASSES[name], predicted[name] * 100, f"{predicted[name] * 100:+.2f} points")
        for name in prediction["ranking"]
    ]
    share_rows = [
        (CLASSES[name], shares[name], percent(shares[name])) for name in prediction["ranking"]
    ]

    tiles = "\n".join(
        [
            tile(
                "Does it pick next month's winner?",
                "Inconclusive",
                f"Its ranking is above zero but not clearly (t {full['ic_t']:.2f}; {T_BAR} was "
                "needed), and it picked the winner no more often than the simple rule.",
                "warn",
            ),
            tile(
                "Does liquidity help?",
                "Not supported",
                f"Without the liquidity inputs the model ranks as well (difference "
                f"{adds['mean_ic_difference']:.3f}, t {adds['t']:.2f}). The test could only have "
                "detected a large effect.",
                "bad",
            ),
            tile(
                "Months it picked the winner",
                f"{hits} of {months}",
                f"{percent(full['hit_rate'])}. Picking at random: {percent(full['chance'])}. "
                f"The simple rule: {momentum_hits} months.",
            ),
            tile(
                "Ranking skill (IC)",
                f"{full['mean_ic']:.3f}",
                "How well the predicted order matches the actual one: 1 is perfect, 0 is none. "
                f"The simple rule: {momentum['mean_ic']:.3f}.",
            ),
        ]
    )
    latest_data = ", ".join(
        f"{CLASSES[name]} {month}" for name, month in summary["last_month_with_data"].items()
    )

    body = f"""
<header>
  <p class="kicker">Following the money · experiment E001</p>
  <h1>How the model did</h1>
  <p class="lead">Each month, the model ranks six asset classes (global equities, government bonds,
  gold, commodities, Bitcoin and real estate) by how well it expects each to do over the next
  month, relative to the others. It learns from each class's own recent returns and from global
  liquidity: the balance sheets of the Federal Reserve, the European Central Bank and the Bank of
  Japan, US money supply and interest rates. It was tested as if run live, month by month, over
  {months} months ({html.escape(summary["scored_months"])}), each month using only what was known
  at the time.</p>
  <p class="advice">Output of a model built for a university course (MPMD2.3 Emerging Technologies and
  AI). <strong>Not investment advice.</strong> The model's design (decision 0035) is still
  a proposal.</p>
</header>

<section>
  <h2>The result in one sentence</h2>
  <p class="headline">The simplest rule, “last month's best stays best”, did as well as the model or
  better on both measures: it picked the winner in {momentum_hits} months against the model's {hits},
  and its ranking skill was {momentum["mean_ic"]:.3f} against {full["mean_ic"]:.3f}.</p>
  <div class="tiles">{tiles}</div>
</section>

<section>
  <h2>Did it pick the winner? Before and after Bitcoin joined</h2>
  <p>Bitcoin enters the model in {html.escape(split[-1]["first"])}, once there are three years of it
  to learn from. Before that, the model picked the winner no more often than chance. After, it did
  better, mostly by picking Bitcoin (next section).</p>
  {"".join(period_html)}
</section>

<section>
  <h2>What it picked against what won, since Bitcoin joined</h2>
  <p>Over these {six_months} months the model picked Bitcoin as the best class in
  {six["bitcoin"]["picked"]} months; Bitcoin was in fact the best in {six["bitcoin"]["won"]}
  of them. Bitcoin was chosen as one of the six classes in 2026, when its rise was known: that is
  hindsight the model benefits from.</p>
  {bars(pick_rows)}
</section>

<section>
  <h2>Ranking skill, year by year</h2>
  <p>The model's mean ranking skill (IC) in each calendar year; the number of months scored is in
  brackets. It is positive in {positive} of {len(years)} years{zero_text}. Four years, 2017, 2020, 2021 and
  2025, carry all of it: the other years together are below zero. So the result rests on a few
  episodes.</p>
  {bars(year_rows)}
</section>

<section>
  <h2>If one had held its pick each month</h2>
  <p class="caveat">Secondary, and <strong>not returns an investor could have earned</strong>: gold and
  commodities are monthly averages, the house price index cannot be bought, and costs are left out.</p>
  <table>
    <thead><tr><th></th><th>Mean a year</th><th>Swings (volatility)</th><th>Sharpe ratio</th>
    <th>Largest fall</th></tr></thead>
    <tbody>
      <tr><th>Holding the model's pick</th><td>{percent(pick["mean"])}</td>
      <td>{percent(pick["volatility"])}</td><td>{pick["sharpe"]:.2f}</td>
      <td>{percent(pick["max_drawdown"])}</td></tr>
      <tr><th>Holding all classes equally</th><td>{percent(equal["mean"])}</td>
      <td>{percent(equal["volatility"])}</td><td>{equal["sharpe"]:.2f}</td>
      <td>{percent(equal["max_drawdown"])}</td></tr>
    </tbody>
  </table>
  <p>The pick's higher average came with {pick["volatility"] / equal["volatility"]:.1f} times the
  swings and a fall of {percent(pick["max_drawdown"])} at its worst. Per unit of risk (the Sharpe
  ratio), holding all classes equally did better.</p>
</section>

<section>
  <h2>Where the model expects money to flow next</h2>
  <p>The newest prediction, made at the end of {html.escape(prediction["made_at_end_of"])} for
  {html.escape(prediction["predicts"])}. That month is already over: equity returns are published one
  to two months late, so the newest complete prediction is always behind. Newest data per class:
  {html.escape(latest_data)}.</p>
  <h3>Predicted return relative to the average of all six, next month</h3>
  {bars(ranking)}
  <h3>The model's tilt</h3>
  <p>Each class gets a share in proportion to its predicted relative return if that is positive, and
  none otherwise (decision 0035). Whether this describes where money will flow, or how one should
  allocate, is still an open question of the project (open question 12). It is not a recommendation.</p>
  {bars(share_rows, scale=1.0)}
</section>

<section class="two">
  <div>
    <h2>What it did</h2>
    <ul>
      <li>Ranked the six classes better than chance on average, but not clearly enough to rule out
      luck (t {full["ic_t"]:.2f}).</li>
      <li>Beat chance after Bitcoin joined, largely by picking Bitcoin.</li>
    </ul>
    <h2>What it did not</h2>
    <ul>
      <li>Beat the simple rule “last month's best stays best”.</li>
      <li>Show that liquidity helps at a one-month horizon. The test could only have detected a
      large effect, so a small one is not ruled out.</li>
    </ul>
  </div>
  <div>
    <h2>Caveats</h2>
    <ul>
      <li><strong>Hindsight.</strong> Bitcoin was chosen as a class in 2026, when its rise was known.</li>
      <li><strong>Revised data.</strong> The house price index and US money supply are used as revised
      today, not as first published.</li>
      <li><strong>A few years.</strong> The result rests on 2017, 2020, 2021 and 2025.</li>
      <li><strong>Why the simple rule does well is untested.</strong> A hypothesis: gold and
      commodities are monthly averages and the house price index is smoothed, so their returns carry
      on into the next month.</li>
      <li><strong>The model without liquidity</strong> picked the winner in
      {round(trend["hit_rate"] * months)} months, more than the full model.</li>
    </ul>
  </div>
</section>

<section>
  <h2>What would have to be tested next</h2>
  <ul>
    <li>Whether the simple rule still wins with month-end market prices instead of monthly averages
    and a smoothed index (the hypothesis above).</li>
    <li>Whether the model's ranking comes mostly from each class's average past performance rather
    than from trend or liquidity.</li>
    <li>Whether liquidity helps over a longer horizon than one month, or with a test able to detect a
    smaller effect than this one could.</li>
  </ul>
  <p>Each would be a new experiment, with its rules written down before it is run.</p>
</section>

<section class="small">
  <h2>Words used on this page</h2>
  <dl>
    <dt>Relative return</dt><dd>A class's return in a month minus the average of all classes that month.</dd>
    <dt>Hit rate</dt><dd>The share of months in which the class the model ranked first was the actual best.</dd>
    <dt>Ranking skill (IC, information coefficient)</dt><dd>The rank correlation between the predicted and
    the actual order of the classes in a month (Spearman), averaged over all months.</dd>
    <dt>t</dt><dd>How far an average is from zero, in standard errors. E001 set {T_BAR} as the bar for a
    clear result before it was run.</dd>
    <dt>Tested as if run live (walk-forward)</dt><dd>Each month the model is fitted only on earlier months,
    using each figure only from when it was published, and then predicts the next month.</dd>
    <dt>Sharpe ratio</dt><dd>Return above the risk-free rate per unit of volatility.</dd>
    <dt>Largest fall (maximum drawdown)</dt><dd>The deepest drop from a peak.</dd>
  </dl>
  <h2>Data</h2>
  <ul>
    <li>Board of Governors of the Federal Reserve System: balance sheet, US money supply (M2), federal
    funds rate, exchange rates and 10-year Treasury yield; via FRED, Federal Reserve Bank of St. Louis.</li>
    <li>European Central Bank: total assets; via FRED. Used with citation.</li>
    <li>Bank of Japan: total assets; via FRED. Used with citation.</li>
    <li>Coinbase: Bitcoin price; via FRED. Used with citation.</li>
    <li>Federal Housing Finance Agency: US house price index; via FRED.</li>
    <li>World Bank, Commodity Price Data (the Pink Sheet): gold and commodity index; CC BY 4.0.</li>
    <li>Kenneth R. French Data Library: developed-markets returns (terms of use not confirmed).</li>
  </ul>
  <p>The full method, results and caveats are in the project's experiment log (knowledge/experiments.md,
  entry E001).</p>
</section>
"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>How the model did · experiment E001 · Following the money</title>
<style>{STYLE}</style>
</head>
<body>
<main>{body}</main>
</body>
</html>
"""


# The page's styles. System fonts only, so nothing is fetched; print-color-adjust
# keeps the bars when the page is printed or saved as PDF (browsers drop
# background colours when printing unless told otherwise).
STYLE = """
:root { --text: #1c2230; --muted: #5f6878; --line: #dde1e8; --bg: #ffffff; --soft: #f4f5f7;
        --bar: #2f5bd3; --neg: #c2410c; --warn: #8a5a00; --warn-soft: #fbf0d9;
        --bad: #b3261e; --bad-soft: #fbe4e2; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; background: var(--bg); color: var(--text);
       font: 15px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width: 900px; margin: 0 auto; padding: 32px 20px 64px; }
.kicker { color: var(--muted); font-size: 13px; text-transform: uppercase; letter-spacing: 0.06em; margin: 0; }
h1 { font-size: 30px; margin: 4px 0 10px; }
h2 { font-size: 19px; margin: 34px 0 8px; }
h3 { font-size: 14px; margin: 18px 0 6px; color: var(--muted); }
.lead { font-size: 16px; }
.advice { background: var(--soft); border-left: 4px solid var(--muted); padding: 8px 12px; font-size: 14px; }
.headline { font-size: 17px; font-weight: 600; }
.caveat { background: var(--warn-soft); padding: 8px 12px; border-radius: 6px; font-size: 14px; }
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; margin-top: 14px; }
.tile { border: 1px solid var(--line); border-radius: 10px; padding: 12px 14px; break-inside: avoid; }
.tile.warn { background: var(--warn-soft); }
.tile.bad { background: var(--bad-soft); }
.tile-title { font-size: 13px; color: var(--muted); }
.tile-value { font-size: 24px; font-weight: 700; margin: 2px 0; }
.tile-note { font-size: 12.5px; color: var(--muted); }
.bars { margin: 6px 0 4px; }
.bar-row { display: grid; grid-template-columns: minmax(150px, 34%) 1fr 92px; align-items: center;
           gap: 10px; padding: 3px 0; font-size: 13.5px; break-inside: avoid; }
.track { position: relative; height: 14px; background: var(--soft); border-radius: 3px; }
.bar { position: absolute; top: 0; height: 14px; border-radius: 3px; background: var(--bar);
       outline: 1px solid var(--bar); }
.bar.neg { background: var(--neg); outline-color: var(--neg); }
.centre { position: absolute; left: 50%; top: -2px; bottom: -2px; width: 1px; background: var(--muted); }
.bar-value { font-variant-numeric: tabular-nums; color: var(--muted); }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 14px; }
th, td { border-bottom: 1px solid var(--line); padding: 6px 8px; text-align: right; }
th:first-child, tbody th { text-align: left; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }
.small { font-size: 13.5px; color: var(--muted); }
.small h2 { color: var(--text); font-size: 16px; }
dt { font-weight: 600; color: var(--text); margin-top: 6px; }
dd { margin: 0 0 4px; }
@media (max-width: 640px) { .two { grid-template-columns: 1fr; } .bar-row { grid-template-columns: 1fr; } }
@media print { main { padding: 0; } section { break-inside: avoid-page; } }
"""


def write(results_dir: Path = RESULTS) -> Path:
    """Build the page from results_dir and save it there as e001_report.html; return its path."""
    path = results_dir / PAGE
    path.write_text(page(load(results_dir)), encoding="utf-8", newline="\n")
    return path


def main() -> None:
    """Rebuild results/e001_report.html from the committed results. Downloads nothing."""
    print(f"Wrote {write()}")


if __name__ == "__main__":
    main()
