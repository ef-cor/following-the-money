"""Following the money: data, model and evaluation for the core model (decision 0035).

- sources.py   downloads the data series of decision 0034 and reads them
- dataset.py   turns them into monthly asset returns and liquidity figures
- model.py     the inputs, the ridge regression and the month-by-month test
- evaluate.py  the measures that compare the model with the baselines
- run.py       runs experiment E001 and writes the results

Run it with `uv run python -m following_money.run`.
"""
