# Change-Point Detection for Network Surveillance

SDET course project — Anish Toshniwal, Saumya Vira, Shrenil Patel, Het Selarka.

We treat network intrusion detection on CIC-IDS-2017 as a sequential change-point problem and compare
classical tests (CUSUM, GLR-CUSUM, AR-whitened GLR-CUSUM, Shiryaev–Roberts, EWMA, NP-CUSUM) with an
LSTM forecaster trained only on normal traffic whose prediction errors feed GLR-CUSUM.

## Deliverables

| | File |
|---|---|
| Final report | [`After Mid Eval/report/SDET_Final_Report.pdf`](After%20Mid%20Eval/report/SDET_Final_Report.pdf) |
| Final slides | `After Mid Eval/report/SDET_Final_Slides.pdf` |
| Final code | [`After Mid Eval/`](After%20Mid%20Eval/) — see its README to reproduce every result |
| Mid-evaluation report and slides | [`Mid Eval/`](Mid%20Eval/) |
| Mid-evaluation simulations | [`Mid Eval/Synthetic Simulations/`](Mid%20Eval/Synthetic%20Simulations/) |

## Layout

```
After Mid Eval/          final phase: code, small derived data, results, report
  report/                final report PDF, slides PDF, report figures
  src/                   all code
  data/                  per-bin traffic counts and attack episodes (small, derived)
  results/cv/            cross-validation runs, delay tests, leakage check
  results/ar/            autoregressive order and whiteness diagnostics
Mid Eval/                mid-evaluation report, slides and synthetic simulations
```

The CIC-IDS-2017 dataset (about 52 GB) is not included; see `After Mid Eval/README.md`.
