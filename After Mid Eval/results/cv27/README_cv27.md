# `results/cv27/` — the CV comparison scored on all 27 labelled episodes

Produced 2026-11-30 → 2026-12-01 on branch `cv27-all-episodes` (not committed), following
`PROMPT_rescore_27_episodes.md`. Full record of commands, times, code changes and decisions:
[`../../CHANGES_cv27.md`](../../CHANGES_cv27.md). This file lists what exists and what it means; it
contains no interpretation of the results.

## What was run

The same 7 cross-validation runs as `results/cv/`, with every protocol setting unchanged (folds, 20 %
calibration chunk, 10-min embargo, 10 FA/h targets, reset-after-alarm, scoring windows
`[start − pre_tol, end + grace]`, delay rule, LSTM grid and selection, seeds, `n_h`, NUNC skipped at
1 s), including the oracle frontier. The only behavioural change: detections are scored on **all 27
episodes** (`--episodes all`): the 20 main episodes plus the 7 fragments of 1–7 flows. False alarms
are counted exactly as before (all 27 episode windows were already excluded from the FA count).

| run | command (`.venv/bin/python src/run_cv.py …`, plus `--episodes all --outdir cv27 --cores 0-11`) |
|---|---|
| `pcap10_static_lodo` | `pcap10 static lodo --seeds 5 --threads 3` |
| `pcap10_adaptive_lodo` | `pcap10 adaptive lodo --seeds 5 --threads 3` |
| `pcap10_static_forward` | `pcap10 static forward --seeds 5 --threads 3` |
| `pcap10_adaptive_forward` | `pcap10 adaptive forward --seeds 5 --threads 3` |
| `pcap60_static_lodo` | `pcap60 static lodo --seeds 5 --threads 3` |
| `pcap60_adaptive_lodo` | `pcap60 adaptive lodo --seeds 5 --threads 3` |
| `pcap1_static_lodo` | (a) `pcap1 static lodo --no-lstm --skip NUNC-Local --n_h 20 --threads 3`, then (b) `pcap1 static lodo --seeds 2 --only LSTM-CUSUM,LSTM-Shiryaev-Roberts,LSTM-GLR-CUSUM,LSTM-Shewhart --n_h 20 --threads 4` |

Summaries: `src/cv_summary.py --root cv27 --episodes {27,20} <run>` and
`src/delay_analysis.py --root cv27 --episodes {27,20}`; reproduction report and fragment table:
`scripts/cv27_postprocess.py`.

## Where everything is

| path | content |
|---|---|
| `<run>/operating_points.csv`, `per_episode.csv`, `frontier.csv`, `thresholds.csv`, `runtime.csv`, `info.json`, `log.txt` | the same files as in `results/cv/<run>/`, with the extra columns below |
| `<run>/summary_table_27.csv`, `summary_<run>_27.md`, `<run>/tradeoff_traincal_27.png` | summaries over the **27** episodes |
| `<run>/summary_table_20.csv`, `summary_<run>_20.md`, `<run>/tradeoff_traincal_20.png` | summaries over the **20** main episodes (used for the reproduction check) |
| `delay_<run>_27.csv`, `delay_tests_27.csv/.md` | delay analysis over 27 episodes |
| `delay_<run>_20.csv`, `delay_tests_20.csv/.md` | delay analysis over 20 episodes (reproduction check) |
| `fragment_detections.csv` | detection of each of the 7 fragments, per run × method (raw data) |
| `REPRODUCTION_CHECK.md` | 20-episode outputs of this rerun vs `results/cv/` |
| `<run>/models/<test_day>_seed<k>.pt` | every LSTM used (state_dict, input `mu`/`sd`, `L`, `hidden`, `d`, training info); load with `lstm_forecast.Forecaster(d, hidden)` |
| `<run>/alarms.npz` | train-calibrated alarm indices; key `method\|seed\|test_day\|target` (seed `None` for non-LSTM methods, target e.g. `0.5`, `1`) |
| `<run>/stats.npz` | float32 test-day statistic path; key `method\|seed\|test_day` |
| `logs/` | per-run logs (`<run>.log`), reproduction checks (`<run>.check.txt`), driver log and state, post-processing log |

`delay_analysis.py` uses the same default run list as for `results/cv/`: it leaves out
`pcap10_adaptive_forward` on purpose, because nothing in that run reaches ≤ 1 FA/h (no matched
operating point exists). Its `cv_summary` files are produced.

Sizes: all `stats.npz` together 22 MB (largest `pcap1_static_lodo/stats.npz`, 14 MB); all `models/`
8.3 MB; the whole folder 43 MB. No file exceeds 50 MB, so `.gitignore` was not changed.

## New columns

| file | column | meaning |
|---|---|---|
| `per_episode.csv` | `s` | episode start bin within its day (the safe episode key is `day\|label\|s`) |
| `per_episode.csv` | `main` | `True` for the 20 main episodes (≥ 10 attack flows), `False` for the 7 fragments |
| `operating_points.csv`, `frontier.csv` | `n_detected_20`, `n_episodes_20`, `median_delay_s_20` | detections, number of scored episodes and median delay (s) over the 20 main episodes |
| `operating_points.csv`, `frontier.csv` | `n_detected_27`, `n_episodes_27`, `median_delay_s_27` | the same over all 27 episodes |
| `operating_points.csv`, `frontier.csv` | `n_detected`, `n_episodes`, `median_delay_s` (and `mean_delay_s`) | original names, filled with the **20-episode** values so existing readers still work |
| `info.json` | `episodes_mode`, `threads`, `cores`, `versions`, `runs` | scoring mode, thread setting, CPU cores, library versions, `--only` reruns |
| `fragment_detections.csv` | `fragment_id` | 1–7 as in Appendix A of the instruction file (ordered by start time) |
| `fragment_detections.csv` | `detected`, `delay_s` | at the method's loosest train-cal target with seed-mean measured FA/h ≤ 1; seeds by majority vote; delay = median over detecting seeds; `n/r` if no target meets FA/h ≤ 1 |
| `fragment_detections.csv` | `near_main_episode` | `True` if the first alarm inside the fragment's scoring window is within ±10 min of the scoring window `[s − pre_tol, e + grace]` of any main episode on the same day (majority over detecting seeds; empty if not detected) |
| `fragment_detections.csv` | `target_fa`, `fa_per_hour`, `seeds` | the matched target, its seed-mean measured FA/h, number of seeds |

## Reproduction result (20 episodes, vs `results/cv/`)

Check: `src/check_cv27.py` per run (`logs/<run>.check.txt`) and `REPRODUCTION_CHECK.md` for the summaries.

| run | deterministic methods | torch methods (LSTM-*, AE*) |
|---|---|---|
| `pcap10_static_lodo` | identical | PASS (identical thresholds) |
| `pcap10_adaptive_lodo` | identical | PASS (identical thresholds) |
| `pcap10_static_forward` | identical | PASS (max Δ seed-mean detections 0.2) |
| `pcap10_adaptive_forward` | identical | PASS (Δ detections 0; max Δ FA/h 0.01) |
| `pcap60_static_lodo` | identical | PASS (Δ 0) |
| `pcap60_adaptive_lodo` | identical | PASS (Δ 0) |
| `pcap1_static_lodo` | identical | PASS (identical thresholds) |

No WARN results. Thread settings as in the commands above; no `--threads 2/4` retries were needed.
