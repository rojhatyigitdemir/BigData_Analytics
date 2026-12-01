# Stock reaction to timely-response deterioration (exploratory)

Listed firm-months with returns: 7,627; stocks: 100; deterioration onsets: 82.

## Abnormal return (vs SPY), onsets vs normal months, month fixed effects, SE clustered by stock

| sample | window | onsets | mean onsets | median onsets | % negative | mean normal | diff (FE) | p |
|---|---|---|---|---|---|---|---|---|
| all listed | pre | 81 | -1.2% | -0.7% | 52% | +0.1% | -1.5% | 0.593 |
| all listed | during | 82 | -4.0% | -2.6% | 57% | +0.1% | -4.2% | 0.126 |
| all listed | post | 79 | -2.7% | -2.8% | 59% | -0.0% | -2.2% | 0.405 |
| direct listing only | pre | 55 | +0.2% | +1.5% | 48% | +0.6% | -0.6% | 0.887 |
| direct listing only | during | 56 | -3.7% | -0.6% | 52% | +0.5% | -4.6% | 0.220 |
| direct listing only | post | 53 | -0.5% | -3.5% | 57% | +0.4% | -0.6% | 0.866 |

Robustness vs XLF (financials ETF) is in car_onsets_vs_normal.csv.

## Size of the jump (continuous)

- SPY, all listed: -0.7% abnormal return per +10 pt jump in the untimely rate (p = 0.529, n = 7,627)
- SPY, direct listing only: -0.8% abnormal return per +10 pt jump in the untimely rate (p = 0.527, n = 5,669)
- XLF, all listed: -0.7% abnormal return per +10 pt jump in the untimely rate (p = 0.529, n = 7,627)
- XLF, direct listing only: -0.8% abnormal return per +10 pt jump in the untimely rate (p = 0.527, n = 5,669)

## Worst and best onsets (during window)

| company                              | ticker   | link   | month               |   late_past12 |   late_next3 |   car_pre |   car_during |   car_post |
|:-------------------------------------|:---------|:-------|:--------------------|--------------:|-------------:|----------:|-------------:|-----------:|
| Americas Car-Mart, Inc.              | CRMT     | direct | 2026-06-01 00:00:00 |         0.004 |        0.064 |    -0.955 |       -0.716 |    nan     |
| LD Holdings Group, LLC               | LDI      | direct | 2021-04-01 00:00:00 |         0.005 |        0.070 |   nan     |       -0.629 |     -0.457 |
| OPORTUN FINANCIAL CORPORATION        | OPRT     | direct | 2020-02-01 00:00:00 |         0.020 |        0.083 |     0.057 |       -0.549 |      0.188 |
| LD Holdings Group, LLC               | LDI      | direct | 2023-07-01 00:00:00 |         0.008 |        0.074 |     0.165 |       -0.516 |      1.118 |
| LD Holdings Group, LLC               | LDI      | direct | 2026-04-01 00:00:00 |         0.006 |        0.062 |    -0.320 |       -0.459 |     -0.446 |
| SANTANDER BANK, NATIONAL ASSOCIATION | SAN      | parent | 2020-01-01 00:00:00 |         0.021 |        0.071 |    -0.071 |       -0.424 |     -0.141 |
| OPORTUN FINANCIAL CORPORATION        | OPRT     | direct | 2019-12-01 00:00:00 |         0.022 |        0.143 |     0.344 |       -0.410 |      0.199 |
| Tesla, Inc.                          | TSLA     | direct | 2023-12-01 00:00:00 |         0.000 |        0.167 |    -0.082 |       -0.398 |      0.080 |

| company                      | ticker   | link   | month               |   late_past12 |   late_next3 |   car_pre |   car_during |   car_post |
|:-----------------------------|:---------|:-------|:--------------------|--------------:|-------------:|----------:|-------------:|-----------:|
| Skrill USA, Inc.             | PSFE     | parent | 2024-04-01 00:00:00 |         0.000 |        0.062 |    -0.080 |        0.340 |     -0.020 |
| Remitly, Inc.                | RELY     | direct | 2022-12-01 00:00:00 |         0.025 |        0.091 |    -0.039 |        0.350 |      0.024 |
| World Acceptance Corporation | WRLD     | direct | 2020-06-01 00:00:00 |         0.000 |        0.088 |     0.015 |        0.427 |     -0.076 |
| Tesla, Inc.                  | TSLA     | direct | 2024-10-01 00:00:00 |         0.067 |        0.167 |     0.064 |        0.491 |     -0.225 |
| Sezzle Inc.                  | SEZL     | direct | 2024-05-01 00:00:00 |         0.015 |        0.100 |     0.943 |        0.579 |      1.414 |
