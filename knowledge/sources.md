# Sources

Everything used in this project that was not created in it, with its licence. The course requires this; nothing external is used before it has a row here. The `add-source` skill describes the procedure.

## Data

The series chosen in [0034](decisions/0034-free-monthly-data-for-the-assets-and-liquidity-not-committed.md), and the four policy-rate series that are the briefing's evidence ([0043](decisions/0043-the-briefing-is-written-by-claude-through-claude-code-with-policy-decisions-from-fred-as-evidence.md); first and last dates read from the downloaded files and terms from FRED's pages on 2026-12-06 and 2026-12-07). They are downloaded into `data/raw/` when the model runs, and that folder is not committed. First dates were read from the downloaded files and terms from each provider's page, on 2026-12-05. The publication delays are the usual ones from memory, not read from a release calendar, so each is marked "not confirmed".

| Name | Provider | Identifier | Frequency | First date | Publication delay | Licence or terms | URL | Checked on |
|---|---|---|---|---|---|---|---|---|
| Federal Reserve total assets | Board of Governors of the Federal Reserve System, via FRED | `WALCL` | weekly (Wednesday) | 2002-12-18 | about 1 day (not confirmed) | Public domain (FRED's note for the series) | https://fred.stlouisfed.org/series/WALCL | 2026-12-05 |
| ECB total assets | European Central Bank, via FRED | `ECBASSETSW` | weekly | 1999-01-01 | a few days (not confirmed) | Copyrighted, use with citation (FRED's note) | https://fred.stlouisfed.org/series/ECBASSETSW | 2026-12-05 |
| Bank of Japan total assets | Bank of Japan, via FRED | `JPNASSETS` | monthly | 1998-04-01 | days to weeks (not confirmed) | Copyrighted, use with citation (FRED's note) | https://fred.stlouisfed.org/series/JPNASSETS | 2026-12-05 |
| US dollar per euro | Federal Reserve (H.10), via FRED | `DEXUSEU` | daily | 1999-01-04 | up to a week (not confirmed) | Public domain (FRED's note) | https://fred.stlouisfed.org/series/DEXUSEU | 2026-12-05 |
| Japanese yen per US dollar | Federal Reserve (H.10), via FRED | `DEXJPUS` | daily | 1971-01-04 | up to a week (not confirmed) | Public domain (FRED's note) | https://fred.stlouisfed.org/series/DEXJPUS | 2026-12-05 |
| US money stock M2 | Federal Reserve (H.6), via FRED | `M2SL` | monthly | 1959-01 | about 3 to 4 weeks (not confirmed) | Public domain (FRED's note) | https://fred.stlouisfed.org/series/M2SL | 2026-12-05 |
| Federal funds effective rate, monthly average | Federal Reserve, via FRED | `FEDFUNDS` | monthly | 1954-07 | about 1 day (not confirmed) | Public domain (FRED's note) | https://fred.stlouisfed.org/series/FEDFUNDS | 2026-12-05 |
| 10-year US Treasury yield, constant maturity | Federal Reserve (H.15), via FRED | `DGS10` | daily | 1962-01-02 | about 1 day (not confirmed) | Public domain (FRED's note) | https://fred.stlouisfed.org/series/DGS10 | 2026-12-05 |
| Bitcoin price in US dollars | Coinbase, via FRED | `CBBTCUSD` | daily | 2014-12-01. Joins the analysis after 2008, in 2015 | about 1 day (not confirmed) | Copyrighted, use with citation (FRED's note) | https://fred.stlouisfed.org/series/CBBTCUSD | 2026-12-05 |
| US house price index, purchase-only, seasonally adjusted | Federal Housing Finance Agency, via FRED | `HPIPONM226S` | monthly | 1991-01 | about 2 months (not confirmed) | Public domain (FRED's note) | https://fred.stlouisfed.org/series/HPIPONM226S | 2026-12-05 |
| Federal funds target rate (discontinued) | Board of Governors of the Federal Reserve System (FOMC press release), via FRED | `DFEDTAR` | daily | 1982-09-27; ends 2008-12-15, when the Fed moved to a target range | none: the value is the target in effect on each day (FRED's note) | Public domain, citation requested (FRED's note) | https://fred.stlouisfed.org/series/DFEDTAR | 2026-12-06 |
| Federal funds target range, upper limit | Board of Governors of the Federal Reserve System (FOMC press release), via FRED | `DFEDTARU` | daily | 2008-12-16 | none: "the data updated each day is the data effective as of that day" (FRED's note) | Public domain, citation requested (FRED's note) | https://fred.stlouisfed.org/series/DFEDTARU | 2026-12-06 |
| ECB deposit facility rate | European Central Bank (Key ECB interest rates), via FRED | `ECBDFR` | daily | 1999-01-01 | none: dated by the day a change takes effect, which is after the meeting that decided it (not confirmed how long after) | "Copyright, 2021, European Central Bank (ECB). Reprinted with permission." (FRED's note); cited, not redistributed | https://fred.stlouisfed.org/series/ECBDFR | 2026-12-06 |
| ECB main refinancing operations rate, fixed rate tenders | European Central Bank (Key ECB interest rates), via FRED | `ECBMRRFR` | daily | 1999-01-01 | none: dated by the day a change takes effect (not confirmed how long after the meeting) | "Copyright, 2021, European Central Bank (ECB). Reprinted with permission." (FRED's note); cited, not redistributed | https://fred.stlouisfed.org/series/ECBMRRFR | 2026-12-07 |
| Developed-markets factors: market excess return and risk-free rate | Kenneth R. French Data Library (Fama and French) | `Developed_3_Factors_CSV.zip`, columns `Mkt-RF` and `RF` | monthly | 1990-07 | about 1 to 2 months; the file read on 2026-12-05 ended in 2026-10 | Not confirmed: a free download, but the library states no terms for its data. Cited, not redistributed | https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html | 2026-12-05 |
| Gold price and commodity price index (total), monthly averages | World Bank, Commodity Price Data (the Pink Sheet) | `CMO-Historical-Data-Monthly.xlsx`: sheet "Monthly Prices", column "Gold" ($/troy oz); sheet "Monthly Indices", column "Total Index" (2010=100) | monthly | 1960-01 | early in the following month; the file read on 2026-12-05 ended in 2026-11 | CC BY 4.0 (the World Bank's "Data Access and Licensing" link on the page) | https://www.worldbank.org/en/research/commodity-markets | 2026-12-05 |

## Models, libraries and code

Licences for ruff, pytest, mypy and the packages they depend on were read from the metadata of the installed packages on 2026-12-05. The licences for uv and Python are as stated by their projects and were not re-checked. "Not confirmed" means nobody looked it up.

| Name | By | Version | Licence | URL | Used for |
|---|---|---|---|---|---|
| uv | Astral | 0.12.3 | MIT or Apache-2.0 | https://github.com/astral-sh/uv | Installing Python and the project's dependencies |
| ruff | Astral | 0.17.6 | MIT | https://github.com/astral-sh/ruff | Formatting and linting Python code |
| pytest | pytest-dev | 9.2.0 | MIT | https://github.com/pytest-dev/pytest | Running the tests |
| mypy | The mypy project | 2.4.1 | MIT | https://github.com/python/mypy | Checking that the types in the code fit together |
| Python (CPython) | Python Software Foundation | 3.14 | PSF License 2.0 | https://www.python.org | The language everything is written in; installed by uv |
| actions/checkout | GitHub | v4 | not confirmed | https://github.com/actions/checkout | Fetching the code in continuous integration |
| astral-sh/setup-uv | Astral | v5 | not confirmed | https://github.com/astral-sh/setup-uv | Installing uv in continuous integration |
| Claude Code | Anthropic | 2.1.335 (the binary bundled with the VS Code extension, read with `claude --version` on 2026-12-05) | Proprietary: "© Anthropic PBC. All rights reserved. Use is subject to Anthropic's Commercial Terms of Service" (its LICENSE.md, read 2026-12-05) | https://github.com/anthropics/claude-code | The coding agent that writes most of the code and documents; each session is declared in `knowledge/ai-usage.md`. The attention page also runs it without a chat window (`claude -p`) as the Architect, the Marquee and the Pedagogue (`tools/roles.py`, decisions [0036](decisions/0036-work-moves-through-four-roles-and-the-author-routes-every-step.md) and [0037](decisions/0037-the-page-runs-the-roles-as-headless-claude-code.md)), and, with no tools, as the briefing writer (`following_money/briefing.py`, [0043](decisions/0043-the-briefing-is-written-by-claude-through-claude-code-with-policy-decisions-from-fred-as-evidence.md); version 2.1.337 on the PATH, read 2026-12-06) |
| Claude Opus 5.5 | Anthropic | `claude-opus-5-5` | not confirmed (Anthropic's terms for the account in use) | https://www.anthropic.com | The model behind most Claude Code sessions, the fixed model of the reviewer subagents ([0028](decisions/0028-reviews-run-on-results-and-once-at-the-end.md)), and the model that writes the briefing ([0043](decisions/0043-the-briefing-is-written-by-claude-through-claude-code-with-policy-decisions-from-fred-as-evidence.md)) |
| Claude Fable 5.2 | Anthropic | `claude-fable-5-2` | not confirmed (Anthropic's terms for the account in use) | https://www.anthropic.com | The model behind the first Claude Code session |
| Claude Haiku 5.5 | Anthropic | `claude-haiku-5-5` | not confirmed (Anthropic's terms for the account in use) | https://www.anthropic.com | A `claude-code-guide` subagent in the third session |
| Obsidian | Obsidian | not confirmed (1.9 or later is needed for the live index) | Proprietary, and "free for all purposes, including personal, commercial, and non-profit use" (https://obsidian.md/license, read 2026-12-05) | https://obsidian.md | The author's reader for the knowledge repo, and the live index `knowledge/decisions/index.base` ([minor-decisions.md](decisions/minor-decisions.md)). Not needed to run or test the project |
| pandas | The pandas development team | 3.1.2 | BSD-3-Clause | https://pandas.pydata.org | Reading the downloaded series and lining them up by month |
| NumPy | NumPy developers | 2.5.5 | BSD-3-Clause, with parts under 0BSD, MIT and Zlib | https://numpy.org | The ridge regression and the other calculations of the model |
| openpyxl | Eric Gazoni, Charlie Clark | 3.1.5 | MIT | https://openpyxl.readthedocs.io | Reading the World Bank's Excel file, through pandas |
| SQLite | D. Richard Hipp and the SQLite developers | 3.53.1 (the copy that comes with Python) | Public domain: "SQLite is in the public domain and does not require a license." (https://www.sqlite.org/copyright.html, read 2026-12-05) | https://www.sqlite.org | The Pedagogue's private store of questions, answers and concept notes, `author/pedagogue.db`, with its full-text search (FTS5), through Python's built-in `sqlite3` module ([0036](decisions/0036-work-moves-through-four-roles-and-the-author-routes-every-step.md)). Not committed, and not needed to run or test the model |
| pandas-stubs | The pandas development team | 3.1.2.261202 | BSD-3-Clause | https://github.com/pandas-dev/pandas-stubs | Type information for pandas, so that mypy can check the code that uses it (development only) |

### Experiment E003: the pretrained forecaster (optional `neural` group)

Read on 2026-12-06 from PyPI's JSON API and the Hugging Face model API and cards. Installed only in the optional dependency group `neural`, so continuous integration and the rest of the project do not need them (minor-decisions.md, 2026-12-06, E003).

| Name | By | Version | Licence | URL | Used for |
|---|---|---|---|---|---|
| chronos-forecasting | Amazon (amazon-science) | 3.0.0, released 2026-12-04 | Apache-2.0 (the licence text in its PyPI metadata) | https://pypi.org/project/chronos-forecasting/ | Loading and running Chronos-3 in E003 |
| Chronos-3 base weights | Amazon | `amazon/chronos-3-base`, commit `82143e8cca0640097599f53020829e66423e1f20`, 473M parameters | Apache-2.0 (model card) | https://huggingface.co/amazon/chronos-3-base | The pretrained forecaster of E003, used zero-shot. Its card says it "requires a GPU" |
| Chronos-3 small weights | Amazon | `amazon/chronos-3-small`, commit `807c03969daac1d7048aa2af2b7dadcee11d4747`, 156M parameters | Apache-2.0 (model card) | https://huggingface.co/amazon/chronos-3-small | The fallback if base cannot run here within the time limit; for "CPUs with many cores" (model card) |
| Chronos-3 training data list and cutoff | Amazon | `TRAINING_DATA.md` of the base model, same commit | each source under its own licence, as the list gives | https://huggingface.co/amazon/chronos-3-base/blob/main/TRAINING_DATA.md | Cited for the training cutoff (2025-01-15) and the look-ahead table of E003 |
| GiftEvalPretrain | Salesforce | not confirmed | Apache-2.0 for the parts Chronos-3 lists (TRAINING_DATA.md); the collection as a whole not confirmed | https://huggingface.co/datasets/Salesforce/GiftEvalPretrain | Cited only: part of Chronos-3's training data, checked in E003's look-ahead table. Not downloaded |
| Monash Time Series Forecasting Archive | Godahewa et al. (2021) | not confirmed | CC BY 4.0 (TRAINING_DATA.md) | https://forecastingdata.org | Cited only: part of Chronos-3's training data, checked in E003's look-ahead table. Not downloaded |
| Hugging Face Hub | Hugging Face | the service | terms not checked | https://huggingface.co | The service the weights are downloaded from, once, into the local Hugging Face cache |
| PyTorch | The PyTorch Foundation | 2.15.0 (CPU build for Windows, from PyPI) | Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib (installed metadata) | https://pytorch.org | Runs Chronos-3's network, through chronos-forecasting |
| Transformers | Hugging Face | 5.26.0 | Apache-2.0 (installed metadata) | https://github.com/huggingface/transformers | Loads Chronos-3's weights, through chronos-forecasting |

chronos-forecasting brings these further packages with it; exact versions in `uv.lock`, licences from the installed metadata on 2026-12-07. Apache-2.0: accelerate, huggingface-hub, hf-xet, kernels, safetensors, tokenizers. MIT: einops, filelock, pyyaml, setuptools, pydantic, pydantic-core, typing-inspection, annotated-types, typer, rich, tomlkit, truststore, markdown-it-py, mdurl, h11, anyio. BSD-3-Clause or BSD: fsspec, jinja2, markupsafe, mpmath, networkx, sympy, psutil, click, idna. Other: packaging (Apache-2.0 or BSD-2-Clause), regex (Apache-2.0 and CNRI-Python), tqdm (MPL-2.0 and MIT), shellingham (ISC).

pandas, NumPy and openpyxl bring python-dateutil (BSD-3-Clause), tzdata (Apache-2.0) and et-xmlfile (MIT) with them; licences from the installed metadata.

The three Python tools bring ten further packages with them. Their exact versions are in `uv.lock`. Licences, from the installed metadata: ast-serialize, iniconfig, librt, mypy-extensions and pluggy are MIT; colorama is BSD; pygments is BSD-2-Clause; packaging is Apache-2.0 or BSD-2-Clause; pathspec is MPL-2.0; typing-extensions is PSF-2.0.

## Course material

The files in `docs/` other than the author's own outline are the assessment brief and example case studies provided by the lecturer of MPMD2.3 Emerging Technologies and AI.
