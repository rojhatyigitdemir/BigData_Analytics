# Side exploration: do share prices fall when complaint handling deteriorates?

Not part of the graded project. Uses the firm x month panel from the main pipeline,
keeps the 115 CFPB companies that are listed (directly or through a parent group),
and asks whether their shares lag the market in the months when their untimely-response
rate jumps.

- `ticker_map.csv`: CFPB company -> ticker. `link = parent` means the complaints come from a
  subsidiary of a larger listed group (e.g. Nissan Motor Acceptance -> Nissan ADR), so a
  share-price effect is less likely.
- `fetch_prices.py`: monthly returns from Yahoo Finance (yfinance), plus SPY and XLF.
- `analyze.py`: event study. Month t = prediction month; deterioration months = t+1..t+3.
  Abnormal return = stock - SPY (robustness: - XLF). Compares deterioration onsets with
  normal firm-months of the same stocks, month fixed effects, SE clustered by stock.
- `.github/workflows/stock_reaction.yml` runs both scripts on GitHub (the analysis sandbox
  has no internet) and commits `results/` back to this branch.

Descriptive only: a price drop during deterioration does not show that complaints move
prices; both can come from the same underlying problem.
