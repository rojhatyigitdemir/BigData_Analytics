# Stock reaction to timely-response deterioration (exploratory)

Listed firm-months with returns: 7,722; stocks: 102; deterioration onsets: 86.

## Abnormal return (vs SPY), onsets vs normal months, month fixed effects, SE clustered by stock

| sample | window | onsets | mean onsets | median onsets | % negative | mean normal | diff (FE) | p |
|---|---|---|---|---|---|---|---|---|
| all listed | pre | 85 | -1.5% | -0.7% | 52% | +0.2% | -1.5% | 0.561 |
| all listed | during | 86 | -4.2% | -1.9% | 56% | +0.1% | -4.4% | 0.087 |
| all listed | post | 83 | -2.6% | -2.1% | 57% | +0.0% | -2.2% | 0.378 |
| direct listing only | pre | 59 | -0.3% | +1.5% | 48% | +0.7% | -0.6% | 0.861 |
| direct listing only | during | 60 | -3.9% | +0.3% | 50% | +0.6% | -5.1% | 0.148 |
| direct listing only | post | 57 | -0.4% | -3.3% | 55% | +0.4% | -0.8% | 0.815 |

Robustness vs XLF (financials ETF) is in car_onsets_vs_normal.csv.

## Size of the jump (continuous)

- SPY, all listed: -1.3% abnormal return per +10 pt jump in the untimely rate (p = 0.237, n = 7,722)
- SPY, direct listing only: -1.5% abnormal return per +10 pt jump in the untimely rate (p = 0.218, n = 5,764)
- XLF, all listed: -1.3% abnormal return per +10 pt jump in the untimely rate (p = 0.237, n = 7,722)
- XLF, direct listing only: -1.5% abnormal return per +10 pt jump in the untimely rate (p = 0.218, n = 5,764)

## Worst and best onsets (during window)

| company                              | ticker   | link   | month               |   late_past12 |   late_next3 |   car_pre |   car_during |   car_post |
|:-------------------------------------|:---------|:-------|:--------------------|--------------:|-------------:|----------:|-------------:|-----------:|
| Americas Car-Mart, Inc.              | CRMT     | direct | 2026-06-01 00:00:00 |         0.004 |        0.064 |    -0.955 |       -0.716 |    nan     |
| LD Holdings Group, LLC               | LDI      | direct | 2021-04-01 00:00:00 |         0.005 |        0.070 |   nan     |       -0.629 |     -0.457 |
| OPORTUN FINANCIAL CORPORATION        | OPRT     | direct | 2020-02-01 00:00:00 |         0.020 |        0.083 |     0.057 |       -0.549 |      0.188 |
| LD Holdings Group, LLC               | LDI      | direct | 2023-07-01 00:00:00 |         0.008 |        0.074 |     0.165 |       -0.516 |      1.118 |
| LD Holdings Group, LLC               | LDI      | direct | 2026-04-01 00:00:00 |         0.006 |        0.062 |    -0.320 |       -0.459 |     -0.446 |
| Lending Club Corp                    | HAPN     | direct | 2020-04-01 00:00:00 |         0.228 |        0.485 |    -0.293 |       -0.429 |     -0.111 |
| SANTANDER BANK, NATIONAL ASSOCIATION | SAN      | parent | 2020-01-01 00:00:00 |         0.021 |        0.071 |    -0.071 |       -0.424 |     -0.141 |
| OPORTUN FINANCIAL CORPORATION        | OPRT     | direct | 2019-12-01 00:00:00 |         0.022 |        0.143 |     0.344 |       -0.410 |      0.199 |

| company                      | ticker   | link   | month               |   late_past12 |   late_next3 |   car_pre |   car_during |   car_post |
|:-----------------------------|:---------|:-------|:--------------------|--------------:|-------------:|----------:|-------------:|-----------:|
| Skrill USA, Inc.             | PSFE     | parent | 2024-04-01 00:00:00 |         0.000 |        0.062 |    -0.080 |        0.340 |     -0.020 |
| Remitly, Inc.                | RELY     | direct | 2022-12-01 00:00:00 |         0.025 |        0.091 |    -0.039 |        0.350 |      0.024 |
| World Acceptance Corporation | WRLD     | direct | 2020-06-01 00:00:00 |         0.000 |        0.088 |     0.015 |        0.427 |     -0.076 |
| Tesla, Inc.                  | TSLA     | direct | 2024-10-01 00:00:00 |         0.067 |        0.167 |     0.064 |        0.491 |     -0.225 |
| Sezzle Inc.                  | SEZL     | direct | 2024-05-01 00:00:00 |         0.015 |        0.100 |     0.943 |        0.579 |      1.414 |
