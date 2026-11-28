# After Mid Eval — code and results

**Start here: [`FINAL_SUMMARY.md`](FINAL_SUMMARY.md)** (also as [`FINAL_SUMMARY.pdf`](FINAL_SUMMARY.pdf); rebuild with `python src/make_pdf.py FINAL_SUMMARY.md FINAL_SUMMARY.pdf`). It covers the classical vs ML (LSTM) comparison,
the leakage checks, detection delay and the recommendations.
Team slides (15, PowerPoint): [`After_Mid_Eval_Team_Deck.pptx`](After_Mid_Eval_Team_Deck.pptx).
Background: `plan.md` (first phase), `plan_next_steps.md` (this phase, with a log), `results/summary.md`
(pre-mid-eval findings).

## Getting the data
**See [`DATA_GUIDE.md`](DATA_GUIDE.md)** for the full layout, time conventions, file columns,
loading code and evaluation rules.

The CIC-IDS-2017 dataset is **not** in the repository (about 52 GB). Download it from the Canadian
Institute for Cybersecurity and place it next to this folder:
```
SDET/CIC-IDS-2017/PCAPs/                                         Monday-WorkingHours.pcap ... Friday-WorkingHours.pcap
SDET/CIC-IDS-2017/CSVs/GeneratedLabelledFlows/TrafficLabelling /  *.pcap_ISCX.csv (labelled flows; note the trailing space)
```
Copy the labelled-flow CSVs into `data/raw/TrafficLabelling /` for `data_flows.py`.

The small derived files that the experiments need **are** in the repository, so the CV runs work
without the raw data:
- `data/bins_pcap_{1,10,60}s.parquet`
- `data/episodes_60s.csv`
- `data/bins_flow_60s.parquet`

## Layout
```
data/bins_pcap_1s/10s/60s.parquet   causal packet-count features per bin, all 5 days (from PCAPs)
data/bins_flow_60s.parquet          per-minute features from the flow CSVs (has look-ahead, superseded)
data/episodes_60s.csv               27 attack episodes (ground truth; 20 with >= 10 flows are scored)
src/                                code (run from this folder)
results/cv/                         final day-wise / forward CV runs, summaries, delay tests
results/real/, results/synthetic/   pre-mid-eval experiments
```

## Pipeline
| step | command | output |
|---|---|---|
| packet bins | `python src/data_pcap.py` (needs the PCAPs) | `data/bins_pcap_*.parquet` |
| flow bins + episodes | `python src/data_flows.py` (needs the CSVs) | `data/bins_flow_60s.parquet`, `data/episodes_60s.csv` |
| leakage check | `python src/leakage_check.py` | `results/cv/leakage_check.json` |
| AR diagnostics | `python src/ar_diagnostics.py` | `results/ar/` |
| **main CV run** | `python src/run_cv.py pcap10 static lodo` (scale: `pcap1`/`pcap10`/`pcap60`; variant: `static`/`adaptive`; split: `lodo`/`forward`) | `results/cv/<scale>_<variant>_<split>/` |
| CV summary | `python src/cv_summary.py pcap10_static_lodo ...` | `results/cv/summary_<run>.md` |
| delay tests | `python src/delay_analysis.py` | `results/cv/delay_*.csv`, `delay_tests.md` |
| pre-mid-eval | `src/eda.py`, `src/synthetic.py`, `src/run_real.py`, `src/run_ml.py`, `src/make_figures.py` | `results/eda/`, `synthetic/`, `real/`, `figures/` |

Run times on a 12-core laptop (cores 0–11; `run_cv.py` pins itself to them):

| run | time |
|---|---|
| 10 s | about 85 min per run |
| 60 s | about 25 min per run |
| 1 s | about 3 h |

## Environment
```
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/<script>.py
```
