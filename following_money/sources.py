"""Downloads the data series of decision 0034 and reads each into a pandas Series.

Every file is saved in data/raw/ the first time it is needed and read from there
afterwards, so the model can be run again without the internet and always on
the same data. Pass refresh=True to download again. data/ is not committed: the
terms of some providers do not allow passing the data on (knowledge/sources.md).

Downloading and reading are separate functions, so the tests can check the
reading on small samples without the internet.
"""

import io
import re
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}"
FRENCH_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Developed_3_Factors_CSV.zip"
)
# The World Bank changes this address when it publishes a new file each month.
# If the download fails, copy the new link to "Monthly prices" from
# https://www.worldbank.org/en/research/commodity-markets into this constant.
WORLD_BANK_URL = (
    "https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/"
    "related/CMO-Historical-Data-Monthly.xlsx"
)

# Months in the World Bank file are written like "2008M01".
WORLD_BANK_MONTH = re.compile(r"^\d{4}M\d{2}$")


def download(url: str, name: str, refresh: bool = False) -> Path:
    """Save the file at url as data/raw/<name> unless it is there already; return its path."""
    path = RAW / name
    if refresh or not path.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        # Servers look at the "User-Agent" name a request gives. FRED left requests
        # named just "following-the-money" unanswered (tried 2026-12-05) but
        # answers this browser-style name at once.
        agent = "Mozilla/5.0 (compatible; research script)"
        request = urllib.request.Request(url, headers={"User-Agent": agent})
        with urllib.request.urlopen(request, timeout=120) as response:
            path.write_bytes(response.read())
    return path


def parse_fred_csv(text: str) -> "pd.Series[float]":
    """Read a FRED download: a date column and a value column. "." marks a missing value."""
    table = pd.read_csv(io.StringIO(text), na_values=".")
    dates = pd.to_datetime(table.iloc[:, 0])
    values = pd.to_numeric(table.iloc[:, 1], errors="coerce").to_numpy(dtype=float)
    return pd.Series(values, index=pd.DatetimeIndex(dates), name=str(table.columns[1]))


def fred(series_id: str, refresh: bool = False) -> "pd.Series[float]":
    """One FRED series at its own frequency (daily, weekly or monthly)."""
    path = download(FRED_URL.format(series_id), f"fred_{series_id}.csv", refresh)
    return parse_fred_csv(path.read_text(encoding="utf-8"))


def parse_french_csv(text: str) -> "pd.DataFrame":
    """Read the monthly part of a Kenneth French factors file, in percent per month.

    The file starts with a few lines of text, then a header line beginning with a
    comma, then one row per month (YYYYMM), then the same factors per year. Only
    the monthly rows are read: the yearly part starts with a line saying "Annual".
    """
    header: list[str] = []
    rows: dict[pd.Period, list[float]] = {}
    for line in text.splitlines():
        if "Annual" in line:
            break
        fields = [field.strip() for field in line.split(",")]
        if fields[0] == "" and len(fields) > 1 and not header:
            header = fields[1:]
        elif re.fullmatch(r"\d{6}", fields[0]):
            month = pd.Period(f"{fields[0][:4]}-{fields[0][4:]}", freq="M")
            rows[month] = [float(field) for field in fields[1:]]
    table = pd.DataFrame.from_dict(rows, orient="index", columns=header)
    # The file marks missing values as -99.99.
    return table.where(table != -99.99)


def french_developed(refresh: bool = False) -> "pd.DataFrame":
    """Developed-markets factors per month, in percent: Mkt-RF, SMB, HML and RF."""
    path = download(FRENCH_URL, "french_developed_3_factors.zip", refresh)
    with zipfile.ZipFile(path) as archive:
        text = archive.read(archive.namelist()[0]).decode("utf-8", errors="replace")
    return parse_french_csv(text)


def world_bank_column(sheet: "pd.DataFrame", name: str) -> "pd.Series[float]":
    """Read one column of a World Bank Pink Sheet sheet, by the name in its header.

    The sheet is a table read without headers. The column is found by the cell
    that holds its name; the months are the rows whose first cell looks like
    "2008M01". Cells without a number (the file uses "…") become missing values.
    """
    found = sheet.isin([name])
    columns = [column for column in sheet.columns if bool(found[column].any())]
    if len(columns) != 1:
        raise ValueError(f"expected one column called {name!r}, found {len(columns)}")
    first = sheet.iloc[:, 0].astype(str)
    is_month = first.str.match(WORLD_BANK_MONTH.pattern)
    months = pd.PeriodIndex([pd.Period(m.replace("M", "-"), freq="M") for m in first[is_month]])
    values = pd.to_numeric(sheet.loc[is_month, columns[0]], errors="coerce").to_numpy(dtype=float)
    return pd.Series(values, index=months, name=name)


def world_bank(refresh: bool = False) -> "pd.DataFrame":
    """Monthly average gold price ($/troy oz) and the total commodity price index (2010=100)."""
    path = download(WORLD_BANK_URL, "world_bank_pink_sheet_monthly.xlsx", refresh)
    prices = pd.read_excel(path, sheet_name="Monthly Prices", header=None)
    indices = pd.read_excel(path, sheet_name="Monthly Indices", header=None)
    return pd.DataFrame(
        {
            "gold": world_bank_column(prices, "Gold"),
            "commodities": world_bank_column(indices, "Total Index"),
        }
    )
