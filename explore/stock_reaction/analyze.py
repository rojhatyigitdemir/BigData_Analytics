"""Exploratory event study: do listed firms' shares lag the market while their
timely-response performance deteriorates?

Inputs
  data/complaint_panel_public_firms.csv  firm x month panel from the CFPB project (listed firms only)
  data/returns_monthly.csv               monthly returns from fetch_prices.py
  ticker_map.csv                         CFPB company -> ticker (direct listing or parent group)

Timing (month t = the panel row)
  deteriorate = 1 means the untimely rate in months t+1..t+3 jumped (>= +5 pts and >= 2x the past 12 months)
  pre    = abnormal return months t-2..t   (before the deterioration)
  during = abnormal return months t+1..t+3 (the deterioration itself)
  post   = abnormal return months t+4..t+6 (after)
  abnormal return = stock return - SPY return (robustness: - XLF return)

This is descriptive. A stock drop during deterioration does not show that complaints move
prices; both could follow from the same underlying trouble.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(20261204)

# ---------------------------------------------------------------- data
panel = pd.read_csv(HERE / "data" / "complaint_panel_public_firms.csv", parse_dates=["month"])
tmap = pd.read_csv(HERE / "ticker_map.csv")
rets = pd.read_csv(HERE / "data" / "returns_monthly.csv", parse_dates=["month"])

panel = panel.merge(tmap[["company", "ticker", "link", "start"]], on="company", how="inner")
panel = panel[panel["start"].isna() | (panel["month"] >= pd.to_datetime(panel["start"]))]
panel = panel[panel["deteriorate"].notna()].copy()
panel["deteriorate"] = panel["deteriorate"].astype(int)

r = rets.pivot(index="month", columns="ticker", values="ret").sort_index()
months = r.index

def abnormal(bench):
    return r.sub(r[bench], axis=0).drop(columns=["SPY", "XLF"], errors="ignore")

def window_sum(ar, ticker, t, k0, k1):
    """Sum of abnormal returns over months t+k0..t+k1; NaN if any month is missing."""
    if ticker not in ar.columns or t not in ar.index:
        return np.nan
    i = ar.index.get_loc(t)
    if i + k0 < 0 or i + k1 >= len(ar):
        return np.nan
    v = ar[ticker].iloc[i + k0: i + k1 + 1]
    return v.sum() if v.notna().all() else np.nan

# event onset = first month of a run of deterioration months for the firm
panel = panel.sort_values(["company", "month"])
prev = panel.groupby("company")["deteriorate"].shift(1)
prev_month = panel.groupby("company")["month"].shift(1)
consecutive = (panel["month"] - prev_month).dt.days.between(27, 32)
panel["onset"] = ((panel["deteriorate"] == 1) & ~((prev == 1) & consecutive)).astype(int)

results = {}
for bench in ["SPY", "XLF"]:
    ar = abnormal(bench)
    d = panel.copy()
    for name, (k0, k1) in {"pre": (-2, 0), "during": (1, 3), "post": (4, 6)}.items():
        d[f"car_{name}"] = [window_sum(ar, tk, t, k0, k1) for tk, t in zip(d["ticker"], d["month"])]
    d = d[d["car_during"].notna()]
    results[bench] = (d, ar)

d, ar = results["SPY"]
d.to_csv(OUT / "firm_month_car.csv", index=False)

# ---------------------------------------------------------------- 1. onsets vs normal months
def clustered(formula, data):
    data = data.dropna(subset=[c for c in ["car_during", "car_pre", "car_post", "delta_next"] if c in formula])
    m = smf.ols(formula, data=data).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(data["ticker"])[0]})
    return m, len(data)

rows = []
for bench, (dd, _) in results.items():
    for sample_name, sample in {"all listed": dd, "direct listing only": dd[dd["link"] == "direct"]}.items():
        normal = sample[sample["deteriorate"] == 0]
        onset = sample[sample["onset"] == 1]
        for w in ["pre", "during", "post"]:
            col = f"car_{w}"
            sub = sample[(sample["deteriorate"] == 0) | (sample["onset"] == 1)].dropna(subset=[col])
            m, n = clustered(f"{col} ~ onset + C(month)", sub)
            rows.append(dict(benchmark=bench, sample=sample_name, window=w,
                             n_onsets=int(onset[col].notna().sum()),
                             mean_car_onsets=onset[col].mean(), median_car_onsets=onset[col].median(),
                             share_negative_onsets=(onset[col] < 0).mean(),
                             mean_car_normal=normal[col].mean(),
                             diff_month_fe=m.params["onset"], se=m.bse["onset"], p_value=m.pvalues["onset"],
                             n_obs=n))
tab = pd.DataFrame(rows)
tab.to_csv(OUT / "car_onsets_vs_normal.csv", index=False)

# ---------------------------------------------------------------- 2. continuous: size of the jump
cont = []
for bench, (dd, _) in results.items():
    for sample_name, sample in {"all listed": dd, "direct listing only": dd[dd["link"] == "direct"]}.items():
        m, n = clustered("car_during ~ delta_next + C(month)", sample)
        cont.append(dict(benchmark=bench, sample=sample_name,
                         beta_per_10pt_jump=m.params["delta_next"] * 0.10,
                         se=m.bse["delta_next"] * 0.10, p_value=m.pvalues["delta_next"], n_obs=n))
pd.DataFrame(cont).to_csv(OUT / "car_vs_jump_size.csv", index=False)

# ---------------------------------------------------------------- 3. event-time path (-6..+6)
K = range(-6, 7)
def path_with_ci(sample, B=1000):
    rows_, tick_ = [], []
    for tk, t in zip(sample["ticker"], sample["month"]):
        if tk not in ar.columns or t not in ar.index:
            continue
        i = ar.index.get_loc(t)
        if i - 6 < 0 or i + 6 >= len(ar):
            continue
        v = ar[tk].iloc[i - 6: i + 7].to_numpy()
        if np.isnan(v).any():
            continue
        rows_.append(np.cumsum(v)); tick_.append(tk)
    M = np.array(rows_); tick_ = np.array(tick_)
    uniq = np.unique(tick_)
    idx = {u: np.where(tick_ == u)[0] for u in uniq}
    boots = []
    for _ in range(B):                                   # resample firms, not months
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        boots.append(M[np.concatenate([idx[u] for u in pick])].mean(axis=0))
    boots = np.array(boots)
    return M.mean(axis=0), np.percentile(boots, 2.5, axis=0), np.percentile(boots, 97.5, axis=0), len(M), len(uniq)

on_mean, on_lo, on_hi, n_on, n_on_firms = path_with_ci(d[d["onset"] == 1])
nm_mean, nm_lo, nm_hi, n_nm, _ = path_with_ci(d[d["deteriorate"] == 0], B=200)
pd.DataFrame({"k": list(K), "onset_mean": on_mean, "onset_lo": on_lo, "onset_hi": on_hi,
              "normal_mean": nm_mean, "normal_lo": nm_lo, "normal_hi": nm_hi}).to_csv(OUT / "event_path.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 4.6))
ax.axvspan(0.5, 3.5, color="#F7C1C1", alpha=0.45, lw=0, label="Deterioration months (t+1..t+3)")
ax.fill_between(K, on_lo * 100, on_hi * 100, color="#D85A30", alpha=0.18, lw=0)
ax.plot(K, on_mean * 100, color="#993C1D", lw=2, marker="o", ms=4, label=f"Deterioration onsets (n={n_on}, {n_on_firms} stocks)")
ax.fill_between(K, nm_lo * 100, nm_hi * 100, color="#888780", alpha=0.18, lw=0)
ax.plot(K, nm_mean * 100, color="#5F5E5A", lw=1.5, ls="--", label=f"Normal firm-months (n={n_nm:,})")
ax.axhline(0, color="black", lw=0.6)
ax.axvline(0, color="black", lw=0.6, ls=":")
ax.set_xticks(list(K))
ax.set_xlabel("Months relative to prediction month t")
ax.set_ylabel("Cumulative return vs S&P 500 (%)")
ax.set_title("Share price around a deterioration in timely complaint responses")
ax.legend(frameon=False, fontsize=9, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "fig_event_path.png", dpi=160)

# scatter: jump size vs abnormal return during
fig, ax = plt.subplots(figsize=(7, 4.6))
s = d.dropna(subset=["delta_next"])
ax.scatter(s["delta_next"] * 100, s["car_during"] * 100, s=6, alpha=0.25, color="#5F5E5A", lw=0)
e = s[s["onset"] == 1]
ax.scatter(e["delta_next"] * 100, e["car_during"] * 100, s=18, alpha=0.8, color="#D85A30", lw=0, label="Onsets")
ax.axhline(0, color="black", lw=0.6); ax.axvline(0, color="black", lw=0.6)
ax.set_xlabel("Change in untimely rate, next 3 months vs past 12 (pts)")
ax.set_ylabel("Abnormal return, t+1..t+3 (%)")
ax.set_ylim(-80, 80)
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "fig_jump_vs_return.png", dpi=160)

# ---------------------------------------------------------------- 4. onset list + summary
on = d[d["onset"] == 1][["company", "ticker", "link", "month", "late_past12", "late_next3",
                         "car_pre", "car_during", "car_post"]].sort_values("car_during")
on.to_csv(OUT / "onsets_list.csv", index=False)

def pct(x): return f"{x * 100:+.1f}%"
lines = ["# Stock reaction to timely-response deterioration (exploratory)", "",
         f"Listed firm-months with returns: {len(d):,}; stocks: {d['ticker'].nunique()}; "
         f"deterioration onsets: {int(d['onset'].sum())}.", "",
         "## Abnormal return (vs SPY), onsets vs normal months, month fixed effects, SE clustered by stock", "",
         "| sample | window | onsets | mean onsets | median onsets | % negative | mean normal | diff (FE) | p |",
         "|---|---|---|---|---|---|---|---|---|"]
for _, x in tab[tab["benchmark"] == "SPY"].iterrows():
    lines.append(f"| {x['sample']} | {x['window']} | {x['n_onsets']} | {pct(x['mean_car_onsets'])} | "
                 f"{pct(x['median_car_onsets'])} | {x['share_negative_onsets'] * 100:.0f}% | {pct(x['mean_car_normal'])} | "
                 f"{pct(x['diff_month_fe'])} | {x['p_value']:.3f} |")
lines += ["", "Robustness vs XLF (financials ETF) is in car_onsets_vs_normal.csv.", "",
          "## Size of the jump (continuous)", ""]
for x in cont:
    lines.append(f"- {x['benchmark']}, {x['sample']}: {pct(x['beta_per_10pt_jump'])} abnormal return per +10 pt jump "
                 f"in the untimely rate (p = {x['p_value']:.3f}, n = {x['n_obs']:,})")
lines += ["", "## Worst and best onsets (during window)", "", on.head(8).to_markdown(index=False, floatfmt=".3f"),
          "", on.tail(5).to_markdown(index=False, floatfmt=".3f")]
(OUT / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:20]))
