"""Download daily adjusted prices from Yahoo Finance and turn them into monthly returns.

Output: data/returns_monthly.csv with columns ticker, month (YYYY-MM-01), ret
Benchmarks: SPY (US market) and XLF (US financials).
"""
import sys
from pathlib import Path

import pandas as pd
import yfinance as yf

HERE = Path(__file__).resolve().parent
BENCHMARKS = ["SPY", "XLF"]
START = "2016-06-01"   # 12+ months before the first prediction month (Apr 2018)

tickers = sorted(set(pd.read_csv(HERE / "ticker_map.csv")["ticker"]) | set(BENCHMARKS))
print(f"Downloading {len(tickers)} tickers from Yahoo Finance ...")

px = yf.download(tickers, start=START, interval="1d", auto_adjust=True,
                 progress=False, group_by="column", threads=True)["Close"]

# retry tickers the bulk call missed (Yahoo sometimes drops a few under load)
import time
for tk in [t for t in tickers if t not in px.columns or px[t].dropna().empty]:
    for attempt in range(3):
        h = yf.Ticker(tk).history(start=START, interval="1d", auto_adjust=True)
        if not h.empty:
            px[tk] = h["Close"].tz_localize(None).reindex(px.index.tz_localize(None) if px.index.tz else px.index)
            print(f"  retry ok: {tk}")
            break
        time.sleep(3)
    else:
        print(f"  no data: {tk} (delisted or renamed)")

# month-end price -> monthly simple return
month_end = px.resample("ME").last()
rets = month_end.pct_change(fill_method=None)
rets.index = rets.index.to_period("M").to_timestamp()      # label = first day of month

long = (rets.stack().rename("ret").reset_index()
        .rename(columns={"Date": "month", "level_0": "month", "Ticker": "ticker", "level_1": "ticker"}))
long = long.dropna()
long["month"] = pd.to_datetime(long["month"]).dt.strftime("%Y-%m-01")

out = HERE / "data" / "returns_monthly.csv"
long[["ticker", "month", "ret"]].to_csv(out, index=False)

cover = long.groupby("ticker")["month"].agg(["min", "max", "count"])
missing = sorted(set(tickers) - set(cover.index))
cover.to_csv(HERE / "data" / "ticker_coverage.csv")
print(f"Wrote {len(long):,} ticker-months to {out}")
print("No data for:", missing or "none")
if "SPY" in missing:
    sys.exit("Benchmark SPY missing - Yahoo download failed.")
