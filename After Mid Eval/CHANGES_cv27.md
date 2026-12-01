# CHANGES_cv27 — 27-episode rescoring of the CV comparison

Instruction set: `PROMPT_rescore_27_episodes.md` (copy used: `~/Downloads/PROMPT_rescore_27_episodes.md`;
the copy pasted into the chat by the user on 2026-11-30 was checked to have the same content).

## Header

| item | value |
|---|---|
| user | BMIrocks (git user name; no other name given) |
| Q2 machine | (b) another machine — cores **0–11** (the 6 P-cores × 2 threads; 12–19 are E-cores, 3.7 GHz max) |
| Q3 run mode | (b) up to 3 runs in parallel |
| Q4 pause between runs | none (not stated; default taken) |
| Q5 git | (a) no commits, user reviews first (not stated; default taken) |
| extra | laptop power profile switched from `power-saver` to `performance` at the user's request (2026-11-30 17:33) |
| started | 2026-11-30 17:33 IST |
| finished | 2026-12-01 01:55 IST |
| machine | 13th Gen Intel Core i7-13700H, 14 cores / 20 threads (6 P + 8 E), 15 GiB RAM |
| OS | Ubuntu 24.04.4 LTS, Linux 7.0.0-43-generic |
| Python | 3.12.3 (`.venv` in `After Mid Eval/`, created with uv 0.12.22) |
| libraries | numpy 2.5.5 · pandas 3.1.1 · numba 0.68.1 · torch 2.15.0+cpu · scipy 1.18.1 · scikit-learn 1.9.1 · statsmodels 0.15.0 · pyarrow 26.0.1 · matplotlib 3.11.2 · tabulate 0.10.0 · joblib 1.6.0 — all exactly as pinned in `requirements.txt` (torch from the CPU wheel index) |
| branch | `cv27-all-episodes` (created from `main`) |
| starting commit | `b852d912ec866d61c4f6a5095ba9f96486cdba69` |

Note: the reference results were produced on a different machine (Intel Core Ultra 5 225H).

## Code changes

| file | created / modified | what changed | why | default behaviour unchanged: verified by |
|---|---|---|---|---|
| `src/run_cv.py` | modified | `score(..., episodes="main"\|"all")`: with `all` every episode with `s ≥ 0` gets a detection row, and each row carries `s` and `main`; FA computation untouched. New helper `episode_counts()`. `run()` gets `episodes`, `outdir`, `cores`. With `--episodes all`, `operating_points.csv` / `frontier.csv` get `n_detected_20`, `n_episodes_20`, `median_delay_s_20`, `n_detected_27`, `n_episodes_27`, `median_delay_s_27`; the original columns (`n_detected`, `n_episodes`, `median_delay_s`, `mean_delay_s`) hold the 20-episode values. `--outdir` (default `cv`): results in `results/<outdir>/<run>/` (the `--only` merge reads and writes there). When `--outdir` ≠ `cv`: `models/<test_day>_seed<k>.pt` (state_dict, mu, sd, L, hidden, d, training info), `alarms.npz` (key `method\|seed\|test_day\|target`), `stats.npz` (float32, key `method\|seed\|test_day`); an `--only` rerun keeps the other methods' entries. `info.json` gets `episodes_mode`, `threads`, `cores`, `versions` (and `runs` for `--only` reruns) — only for non-default runs. New `--cores` option (default `0-11` = the old hard-coded affinity); the affinity is now set right after argument parsing (still before any torch/numba thread pool starts). | §5.1; user answered (b) to Q2 | `src/test_cv27_changes.py` part 1: `score()` default and `episodes="main"` identical to a frozen copy of the original on 1000 random alarm arrays (pcap60, 5 days); every new output/key is behind `episodes == "all"` or `outdir != "cv"` |
| `src/cv_summary.py` | modified | `--root` (default `cv`; name under `results/` or absolute path) for all reading and writing; `--episodes {20,27}` (default 20) via `select_episodes()`. 20: rows filtered to `main` when present, key `day\|label\|flows`; 27: all rows, key `day\|label\|s`, the `_27` count columns, a `fragments (7)` column in the per-group table. Non-default root or episodes → suffix `_20` / `_27` on `summary_<run>.md`, `summary_table.csv`, `tradeoff_traincal.png`. Text "of 20" now prints the episode count. Argument parsing via argparse (positional run names as before). | §5.2 | `test_cv27_changes.py` part 2: all 7 `summary_<run>.md` and `summary_table.csv` regenerated from a copy of `results/cv/` byte-identical |
| `src/delay_analysis.py` | modified | `--root`, `--episodes {20,27}` via `select_per()` (same key rule as above); suffix `_20`/`_27` for non-default use on `delay_<run>.csv`, `delay_tests.csv/.md`. `RUNS` unchanged (see Problems and decisions). | §5.2 | `test_cv27_changes.py` part 2: all `delay_*.csv`, `delay_tests.csv/.md` byte-identical |
| `src/test_cv27_changes.py` | created | regression check §5.3 | §5.3 | — |
| `src/check_cv27.py` | created | reproduction check §6.1 (deterministic: thresholds / FA rel 1e-9, detections, per-episode rows, frontier; torch: PASS ≤ 1, WARN ≤ 2, FAIL > 2 on per-target seed-mean n_detected_20) | §6.1 | self-test: reference vs itself → all PASS |
| `scripts/run_cv27_all.py` | created | driver for §7 (parallel chains, per-run check, torch retry, crash rule, STOP) | §7 | — |
| `scripts/cv27_postprocess.py` | created | §8: summaries (27/20), `REPRODUCTION_CHECK.md`, `fragment_detections.csv` | §8 | — |

**Regression check (§5.3), 2026-11-30 17:45:** `PASS` — score(): 1000 alarm arrays, 0 failures;
summaries: 22 regenerated files identical to `results/cv/` (`.png` skipped). Before changing any code,
the unmodified scripts were also confirmed to regenerate the same 22 files byte-identically from a
copy (so the reference itself is reproducible).

## Runs

All commands from `After Mid Eval/`, all with `--episodes all --outdir cv27 --cores 0-11`.

| # | command (`.venv/bin/python src/run_cv.py …`) | start | end | wall | threads | cores | exit | check (§6) |
|---|---|---|---|---|---|---|---|---|
| 5 (smoke, §6) | `pcap60 static lodo --seeds 5 --threads 3 --episodes all --outdir cv27 --cores 0-11` | 2026-11-30 17:47:59 | 18:39:08 | 51.1 min (reference 24.9 min: 2.05×) | 3 | 0–11 | 0 | deterministic **PASS** (19/19 identical, max rel. threshold diff 0); torch **PASS** (AE identical; LSTM max rel. threshold diff 3.3e-7, Δ seed-mean n_detected_20 = 0, Δ FA/h = 0 at every target) |

| 2 | `pcap10 adaptive lodo --seeds 5 --threads 3 …` | 2026-11-30 18:39:20 | 21:21:43 | 162.4 min (ref 85.8: 1.9×) | 3 | 0–11 | 0 | deterministic **PASS**; torch **PASS** (LSTM: Δ seed-mean n_detected_20 = 0, Δ FA/h = 0 at every target) |
| 1 | `pcap10 static lodo --seeds 5 --threads 3 …` | 2026-11-30 18:39:20 | 21:25:35 | 166.3 min (ref 87.5: 1.9×) | 3 | 0–11 | 0 | deterministic **PASS**; torch **PASS** (LSTM: Δ = 0, Δ FA/h = 0) |
| 3 | `pcap10 static forward --seeds 5 --threads 3 …` | 2026-11-30 21:21:50 | 2026-12-01 00:41:28 | 199.6 min (ref 64.5: 3.1×; includes the AE oversubscription and pauses) | 3 | 0–11 | 0 | deterministic **PASS**; torch **PASS** (LSTM max rel. threshold diff 0.145; max Δ seed-mean n_detected_20 = 0.2 (LSTM-CUSUM), max Δ FA/h 0.039) |
| 4 | `pcap10 adaptive forward --seeds 5 --threads 3 …` | 2026-11-30 21:25:40 | 2026-12-01 00:55:22 | 209.7 min (ref 51.3: 4.1×; includes AE oversubscription and pauses) | 3 | 0–11 | 0 | deterministic **PASS**; torch **PASS** (AE identical; LSTM max rel. threshold diff 1.8e-3, Δ seed-mean n_detected_20 = 0, max Δ FA/h 0.0098) |
| 6 | `pcap60 adaptive lodo --seeds 5 --threads 3 …` | 2026-12-01 00:41:30 | 01:43:46 | 62.3 min (ref 28.2: 2.2×) | 3 | 0–11 | 0 | deterministic **PASS**; torch **PASS** (LSTM max rel. threshold diff 3.9e-7, Δ = 0, Δ FA/h = 0) |
| 7a | `pcap1 static lodo --no-lstm --skip NUNC-Local --n_h 20 --threads 3 …` | 2026-11-30 18:39:20 | 2026-12-01 00:22:30 | 343.2 min (ref 121.0: 2.8×; includes pauses) | 3 | 0–11 | 0 | checked after 7b |
| 7b | `pcap1 static lodo --seeds 2 --only LSTM-CUSUM,LSTM-Shiryaev-Roberts,LSTM-GLR-CUSUM,LSTM-Shewhart --n_h 20 --threads 4 …` (started after 7a) | 2026-12-01 00:22:30 | 01:49:05 | 86.6 min (ref 55.3: 1.6×; includes a 4-min pause) | 4 | 0–11 | 0 | (7a + 7b) deterministic **PASS**; torch **PASS** (AE and LSTM thresholds identical, Δ = 0) |

For runs 1 and 2 the LSTM thresholds were identical to the reference (rel. diff 0). No torch
retries (`--threads 2/4`) were needed; no run crashed; no STOP condition occurred. Driver finished
2026-12-01 01:49:06. Total wall time of the compute (smoke run start 17:47:59 → last run end 01:49:05):
8 h 01 min.

Remaining runs: launched 2026-11-30 18:39:20 by `scripts/run_cv27_all.py --parallel 3 --pause 0 --cores 0-11 --runs 7,1,2,3,4,6`
(log `results/cv27/logs/driver.log`, state `driver_state.json`); rows added as they finish.

**Artefact check (§6.4), 2026-11-30 18:40:** `models/Wednesday_seed2.pt` (LSTM-CUSUM) and
`models/Friday_seed0.pt` (LSTM-Shewhart) of `pcap60_static_lodo` reloaded; the recomputed test-day
statistic equals the saved `stats.npz` entry exactly (float32, max |diff| = 0).

## Outputs

All under `After Mid Eval/results/cv27/` (43 MB in total), described in `results/cv27/README_cv27.md`.

| path | notes |
|---|---|
| `pcap10_static_lodo/`, `pcap10_adaptive_lodo/`, `pcap10_static_forward/`, `pcap10_adaptive_forward/`, `pcap60_static_lodo/`, `pcap60_adaptive_lodo/`, `pcap1_static_lodo/` | per run: `operating_points.csv`, `per_episode.csv`, `frontier.csv`, `thresholds.csv`, `runtime.csv`, `info.json`, `log.txt`, `alarms.npz`, `stats.npz`, `models/` (LSTMs: 25 per LODO run, 20 per forward run, 10 at 1 s), `summary_table_{20,27}.csv`, `tradeoff_traincal_{20,27}.png`. Folder sizes 3.1–6.2 MB; `pcap1_static_lodo/` 15 MB |
| `pcap1_static_lodo/stats.npz` | **14 MB** (only file over 5 MB) |
| `summary_<run>_{20,27}.md` (14 files) | per-run summaries |
| `delay_<run>_{20,27}.csv` (12 files), `delay_tests_{20,27}.csv/.md` | delay analysis (6 runs; `pcap10_adaptive_forward` left out on purpose) |
| `fragment_detections.csv` | 1218 rows (7 runs × 24–25 methods × 7 fragments) |
| `REPRODUCTION_CHECK.md` | all 7 runs PASS |
| `README_cv27.md` | handover guide |
| `logs/` | `<run>.log` (7a/7b as `pcap1_static_lodo__7a/__7b.log`), `<run>.check.txt`, `<run>.start`, `driver.log`, `driver_state.json`, `driver.out`, `affinity.log`, `serialize.log`, `postprocess.log` |

Totals: `stats.npz` 22 MB, `models/` 8.3 MB — both under 50 MB, so no `.gitignore` lines were added (§9.3).

## Documents changed

- `plan_next_steps.md`: one dated entry (2026-12-01) appended to `## 7. Log`.
- `.gitignore`: unchanged (sizes above).
- Nothing else: `results/cv/`, `data/`, `FINAL_SUMMARY.md/.pdf`, the slide deck, `DATA_GUIDE.md` and
  `README.md` are untouched (`git status` shows no change in them).

## Problems and decisions

- 2026-11-30: `.venv` did not exist (deleted earlier the same day); created fresh per §4.
- "Every detection row gets `s` and `main`" is implemented for `--episodes all` only. In the default
  mode the rows keep their original fields, because §2.4 / §5.3 require the default output and the
  `score(..., episodes="main")` rows to be exactly the old ones.
- Key: the 27-episode summaries use `day|label|s`. The 20-episode summaries keep `day|label|flows`
  (unique among the 20 main episodes) so that the episode order, and with it the bootstrap
  resamples, are exactly those of the reference summaries; otherwise the 20-episode reproduction of
  the confidence intervals could not be exact.
- `delay_analysis.RUNS`: §5.2 asks both to "cover all 7 runs" and to keep skipping
  `pcap10_adaptive_forward` ("nothing in it is reachable at ≤ 1 FA/h"). Read as: the default run list
  stays the same 6 runs, also with `--root cv27`; `pcap10_adaptive_forward` is skipped on purpose
  (documented in `README_cv27.md`). Its per-run summaries (`cv_summary.py`) are still produced.
- `info.json` new keys are written only for non-default runs (`--episodes all` or `--outdir` ≠ `cv`), to
  keep the default output unchanged (§2.4).
- Speed: the smoke run took 2.05× the reference wall time (§7: "more than 2×: tell the user, but
  don't stop" — the user was told). A single run keeps about 7 cores busy (numba/BLAS threads), so the
  three parallel runs compete for the 12 allowed logical CPUs.
- 2026-11-30 19:48 — core restriction gap (also present in the original code): `run_cv.py` sets the
  CPU affinity in `__main__`, after the imports, so threads created at import time (e.g. the BLAS
  pool) kept the full 0–19 mask and some ran on the E-cores 16–17. Fixed without restarting:
  `taskset -a -cp 0-11` on every thread of the three running processes (verified: all 53 threads
  per process allowed 0–11), plus a watcher loop that does the same for every later `run_cv.py`
  process (log `results/cv27/logs/affinity.log`). CPU affinity does not change any computed value.
  For future runs the robust fix is to start the process under `taskset -c <cores>`.
- 2026-11-30 19:48 — thermal throttling: CPU package at 96 °C (limit 100 °C), busy cores at
  3.0–3.3 GHz instead of 4.8–5.0 GHz. Main reason the runs take about 2–2.4× the reference wall
  time. Not changed (hardware); told the user.
- 2026-11-30 23:22 — oversubscription in the autoencoder phase: `AE (unsup.)` / `AE + CUSUM (unsup.)`
  train with torch's default thread count (12 here: `run_cv.py` sets `torch.set_num_threads` only
  for the LSTMs), so three parallel runs in that phase put ~40 busy threads on 12 CPUs (load 42);
  `AE (unsup.)` took 2385–2912 s instead of ~25 s. Mitigation without restarting and without
  changing any setting: two processes were paused with SIGSTOP and resumed with SIGCONT one at a
  time (`scratchpad/serialize_ae.sh`, log `results/cv27/logs/serialize.log`), so each AE phase ran
  alone (static forward then finished `AE + CUSUM` in about 1 min). Pausing changes neither thread
  counts nor any computed value. For a future parallel run: give the AE detectors an explicit
  thread count, or run the AE phases one at a time.
- 2026-12-01 01:23 — the same AE mitigation for `pcap60_adaptive_lodo` (the 1-s LSTM run 7b paused
  01:23:39–01:27:29). Earlier pause windows: 23:22:02–23:31:32 and 23:53:48–00:13:49 (see `serialize.log`).
- `scripts/cv27_postprocess.py` (created for §8): during testing on finished runs, a pandas-3
  behaviour (`NaN` seeds stay missing under `astype(str)`) made `near_main_episode` False for every
  non-LSTM method; fixed by an explicit seed key before the final run. The final table was produced
  after the fix (checked: fragment 7, which lies between two main PortScans, is `near_main_episode =
  True` whenever detected).
- Total time 2026-11-30 17:33 → 2026-12-01 01:55: ~8 h 22 min (setup, code and regression check
  ~15 min; smoke run 51 min; parallel runs 7 h 10 min; post-processing and handover ~6 min).
- STOP handling in the driver: on a STOP condition no new chain is started; chains already running
  are allowed to finish (their results are kept, not used until the STOP is resolved).

## Commits

None (user chose no commits).
