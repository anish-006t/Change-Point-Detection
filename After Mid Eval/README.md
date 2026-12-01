# Final phase — code and results

Report: [`report/SDET_Final_Report.pdf`](report/SDET_Final_Report.pdf).
All commands are run from this folder.

## Environment
```
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

## Data
The CIC-IDS-2017 dataset is not in the repository (about 52 GB). Download it from the Canadian
Institute for Cybersecurity and place it next to this folder:
```
SDET/CIC-IDS-2017/PCAPs/              Monday-WorkingHours.pcap ... Friday-WorkingHours.pcap
data/raw/TrafficLabelling /           *.pcap_ISCX.csv labelled flows (note the trailing space)
```
The small derived files the experiments use are included, so every step below except the first
two runs without the raw data:

| File | Content |
|---|---|
| `data/bins_pcap_{1,10,60}s.parquet` | 13 causal packet-count features per time bin, all five days |
| `data/episodes_60s.csv` | 27 labelled attack episodes (the 20 with at least 10 flows are scored) |
| `data/bins_flow_60s.parquet` | per-minute features from the flow records (look-ahead; used only for comparison) |

## Pipeline

| Step | Command | Output |
|---|---|---|
| Packet bins | `python src/data_pcap.py` (needs the PCAPs) | `data/bins_pcap_*.parquet` |
| Attack episodes | `python src/data_flows.py` (needs the flow CSVs) | `data/episodes_60s.csv` |
| Leakage check | `python src/leakage_check.py` | `results/cv/leakage_check.json` |
| AR diagnostics | `python src/ar_diagnostics.py` | `results/ar/` |
| Main runs | `python src/run_cv.py <scale> <input> <split>` with scale `pcap1`/`pcap10`/`pcap60`, input `static`/`adaptive`, split `lodo`/`forward` | `results/cv/<scale>_<input>_<split>/` |
| Run summaries | `python src/cv_summary.py <run> ...` | `results/cv/summary_<run>.md` |
| Delay tests | `python src/delay_analysis.py` | `results/cv/delay_*.csv`, `delay_tests.md` |
| Report figures | `python src/make_report_figures.py` | `report/figs/` |

`lodo` trains on four days and tests on the fifth; `forward` trains only on earlier days.
Run times on a 12-core laptop: about 85 min per 10-second run, 25 min per 60-second run, 3 h for 1-second.

## Code

| File | Role |
|---|---|
| `src/common.py` | paths, loading, feature transforms, adaptive baseline |
| `src/data_pcap.py`, `src/data_flows.py` | build per-bin counts from PCAPs; attack episodes from flow labels |
| `src/detectors.py` | CUSUM, GLR-CUSUM, Shiryaev–Roberts, EWMA, NP-CUSUM and the other detectors |
| `src/forecast.py` | AR whitening (order by BIC) |
| `src/lstm_forecast.py` | LSTM forecaster (Gaussian NLL, trained on normal traffic only) |
| `src/run_cv.py` | day-wise and forward cross-validation, threshold calibration, scoring |
| `src/delay_analysis.py` | matched operating point, delays, paired tests |
| `src/cv_summary.py`, `src/leakage_check.py`, `src/ar_diagnostics.py` | summaries and checks |
| `src/run_real.py`, `src/run_compare.py`, `src/ml_baselines.py` | shared helpers used by `run_cv.py` |
| `src/make_report_figures.py` | the figures in the report |
