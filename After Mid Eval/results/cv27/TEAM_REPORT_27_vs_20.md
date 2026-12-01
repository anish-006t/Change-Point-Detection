# Rescoring on all 27 attack episodes: what we did and what changed

*Date: 2026-12-01 · branch `cv27-all-episodes`*

## TL;DR

- We reran **all 7 cross-validation runs** and scored them on **27 attack episodes** instead of 20. The 7 new ones are tiny attack "fragments" of 1–7 flows each.
- **The old results reproduce exactly.** On the original 20 episodes, every number matches `results/cv/`. Classical methods are bit-identical. LSTM and autoencoder methods differ by 0 detections.
- **Rankings barely move** (rank correlation 0.96–1.00 in every run). The winner of each run stays the same, except one near-tie at 60 s static.
- **Most tiny fragments cannot be detected.** 2 of the 7 were never caught by any detector. The PortScan fragments that were caught were only caught because a large PortScan attack was happening next to them.
- **Recommendation:** keep the **20-episode results as the headline** and present the 27-episode run as a robustness check.

---

## 1. Why we did this

The dataset (CIC-IDS-2017) labels **27** groups of attack traffic ("episodes"):

- **20 main episodes**: real attacks with ≥ 10 flows (connections), often thousands. All our earlier results (`results/cv/`, `FINAL_SUMMARY.md`) are scored on these 20.
- **7 fragments**: tiny leftovers of 1–7 flows that sit apart in time from the main attacks.

The fragments were never counted as detections or misses. Their time windows were already excluded from the false-alarm count. The question was: **does our evaluation change if we also score these 7?**

### The 7 fragments

| # | day | time | attack | flows | nearest main attack of the same type | likely nature |
|---|---|---|---|---|---|---|
| 1 | Tue | 10:30 | FTP-Patator | 1 | 09:17 (7,937 flows) | straggler after the attack |
| 2 | Wed | 09:01 | DoS slowloris | 1 | 09:48 (5,790 flows) | test connection before the attack |
| 3 | Wed | 14:24 | DoS slowloris | 5 | 09:48 | leftover connections hours later |
| 4 | Thu | 14:19 | Infiltration | 2 | 14:28 (16 flows) | first step, 9 min before |
| 5 | Fri | 09:34 | Bot | 2 | 10:04 (1,964 flows) | warm-up 30 min before |
| 6 | Fri | 13:05 | PortScan | 7 | 13:52 (227 flows) | early probe |
| 7 | Fri | 15:03 | PortScan | 2 | 14:51 / 15:08 (big scans) | pause inside a scanning session |

They are crumbs of real attacks: test connections, stragglers and pauses. Some may also be **labelling errors**, since CIC-IDS-2017 is known to have mislabelled flows (Engelen et al., 2021). Without inspecting packets we cannot tell which.

---

## 2. What we did

### 2.1 Same protocol, one change
Everything is identical to the earlier runs:
- folds: leave-one-day-out and forward-in-time
- calibration chunk (20 %) and 10-min embargo
- false-alarm targets, reset-after-alarm, scoring windows and delay rule
- LSTM grid and selection, 5 seeds, `n_h`, NUNC skipped at 1 s

**The only change:** detections are now scored on all 27 episodes (`--episodes all`). False alarms are counted exactly as before.

### 2.2 Code changes (all backward-compatible: default behaviour is unchanged)

| file | change |
|---|---|
| `src/run_cv.py` | new flags `--episodes {main,all}`, `--outdir` (default `cv`) and `--cores` (default `0-11`); new columns `n_detected_20/27`, `n_episodes_20/27`, `median_delay_s_20/27`; new `per_episode.csv` columns `s` (episode start) and `main`; for non-default runs it also saves every trained LSTM (`models/*.pt`), all alarm times (`alarms.npz`) and the detector statistic streams (`stats.npz`) |
| `src/cv_summary.py` | `--root` and `--episodes {20,27}`; adds a "fragments (7)" column to the per-group table |
| `src/delay_analysis.py` | `--root` and `--episodes {20,27}` |
| `src/check_cv27.py` (new) | checks that a rerun reproduces `results/cv/` on the 20 main episodes |
| `src/test_cv27_changes.py` (new) | regression test: the new scoring gives identical results to the old code on 1,000 random alarm sequences, and the summaries regenerate identically (**PASS**) |
| `scripts/run_cv27_all.py` (new) | driver that runs the 7 runs, 3 in parallel, with automatic checks, retries and stop rules |
| `scripts/cv27_postprocess.py` (new) | builds the summaries, `REPRODUCTION_CHECK.md` and `fragment_detections.csv` |

Nothing in `results/cv/`, `data/`, `FINAL_SUMMARY.*`, `README.md` or `DATA_GUIDE.md` was modified.

### 2.3 How it was run
1. **Regression test** of the code changes: PASS.
2. **Smoke test:** ran one full run first (60 s, static, 51 min) and confirmed it reproduces the old results exactly before launching the rest.
3. **Remaining 6 runs**, 3 in parallel on the P-cores of an i7-13700H laptop.
4. **Every run was checked automatically** against `results/cv/`. All 7 passed with no retries, crashes or stops.
5. **Total time:** about 8 h 20 min (30 Nov 17:33 → 1 Dec 01:55). Runs took 2–4× longer than the originals because 3 ran at once on a laptop throttling at ~95 °C.

Full log of commands, timings and decisions: [`../../CHANGES_cv27.md`](../../CHANGES_cv27.md).

---

## 3. Reproduction: the old results still hold

| run | classical methods | LSTM / autoencoder | verdict |
|---|---|---|---|
| 10 s static LODO | identical | Δ 0 detections | **PASS** |
| 10 s adaptive LODO | identical | Δ 0 | **PASS** |
| 10 s static forward | identical | Δ ≤ 0.2 | **PASS** |
| 10 s adaptive forward | identical | Δ 0 | **PASS** |
| 60 s static LODO | identical | Δ 0 | **PASS** |
| 60 s adaptive LODO | identical | Δ 0 | **PASS** |
| 1 s static LODO | identical | Δ 0 | **PASS** |

Details: [`REPRODUCTION_CHECK.md`](REPRODUCTION_CHECK.md).

---

## 4. Results: 20 episodes (earlier) vs 27 episodes (now)

**How to read the scores:** each score is the number of episodes detected at a **measured 1 false alarm per hour** on unseen test days. "± x" is the spread across LSTM seeds. "≥" is a lower bound. "Rank" is the position within that run.

### 4.1 Best detector per run

| run | best method (20 eps) | score / 20 | best method (27 eps) | score / 27 | 95 % CI (27) |
|---|---|---|---|---|---|
| 60 s adaptive LODO | CUSUM | **16.8** | CUSUM | **20.3** | 16–24 |
| 10 s adaptive LODO | Shiryaev-Roberts | **16.3** | Shiryaev-Roberts | **18.7** | 14–23 |
| 10 s static forward | LSTM-Shewhart | **16.1 ± 0.5** | LSTM-Shewhart | **18.3 ± 0.8** | 13–23 |
| 10 s static LODO | LSTM-Shewhart | **15.9 ± 0.1** | LSTM-Shewhart | **18.9 ± 0.1** | 14–23 |
| 60 s static LODO | LSTM-Shewhart / AR-Shewhart | **15.0** | AR-GLR-CUSUM | **16.5** | 12–21 |
| 1 s static LODO | AE + CUSUM | **≥ 12.0** | AE + CUSUM | **≥ 13.0** | 8–18 |
| 10 s adaptive forward | AR-BOCPD | **≥ 7.0** | AR-BOCPD | **≥ 11.0** | 6–16 |

The only change of winner is at 60 s static, where AR-GLR-CUSUM (16.5) passes LSTM-Shewhart (16.4). The difference is 0.1 of an episode, which is noise.

### 4.2 Top methods in the main runs (20 → 27)

**10 s static, leave-one-day-out** (rank correlation 0.98)

| method | / 20 | rank | / 27 | rank |
|---|---|---|---|---|
| LSTM-Shewhart | 15.9 ± 0.1 | 1 | 18.9 ± 0.1 | 1 |
| AR-Shewhart | 13.2 | 4 | 17.2 | 2 |
| LSTM-GLR-CUSUM | 14.0 ± 0.7 | 2 | 17.0 ± 0.7 | 3 |
| AR-GLR-CUSUM | 12.7 | 5 | 16.0 | 4 |
| Shewhart | ≥ 14.0 | 3 | ≥ 16.0 | 5 |

**10 s adaptive, leave-one-day-out** (rank correlation 0.97)

| method | / 20 | rank | / 27 | rank |
|---|---|---|---|---|
| Shiryaev-Roberts | 16.3 | 1 | 18.7 | 1 |
| CUSUM | 15.0 | 2 | 17.6 | 2 |
| GLR-CUSUM | 14.0 | 3 | 15.0 | 3 |
| Binary-CUSUM | 13.5 | 4 | 14.5 | 4 |
| LSTM-GLR-CUSUM | 12.7 ± 0.8 | 5 | 13.8 ± 1.0 | 5 |

**10 s static, forward in time** (rank correlation 0.97)

| method | / 20 | rank | / 27 | rank |
|---|---|---|---|---|
| LSTM-Shewhart | 16.1 ± 0.5 | 1 | 18.3 ± 0.8 | 1 |
| LSTM-Shiryaev-Roberts | 14.8 ± 0.3 | 2 | 17.6 ± 0.5 | 2 |
| LSTM-CUSUM | 14.7 ± 0.3 | 3 | 17.5 ± 0.6 | 3 |
| LSTM-GLR-CUSUM | 13.9 ± 0.2 | 4 | 16.9 ± 0.2 | 4 |
| AE + CUSUM | 12.1 | 6 | 16.1 | 5 |

**60 s adaptive, leave-one-day-out** (rank correlation 0.96)

| method | / 20 | rank | / 27 | rank |
|---|---|---|---|---|
| CUSUM | 16.8 | 1 | 20.3 | 1 |
| Shiryaev-Roberts | 16.3 | 2 | 20.0 | 2 |
| EWMA | 15.0 | 6 | 18.9 | 3 |
| LSTM-GLR-CUSUM | 15.9 ± 0.4 | 4 | 18.7 ± 0.6 | 4 |
| AR-Shiryaev-Roberts | 14.3 | 10 | 18.3 | 5 |
| LSTM-CUSUM | 16.2 ± 0.6 | 3 | 18.3 ± 1.2 | 6 |

Full tables for every run and method:
- `summary_<run>_27.md` (27 episodes)
- `summary_<run>_20.md` (20 episodes, identical to the old ones)
- delay tests: `delay_tests_27.md` vs `delay_tests_20.md`

### 4.3 Paired tests (LSTM vs classical, exact McNemar)
Adding fragments makes two p-values smaller:

| run | comparison | p (20 eps) | p (27 eps) |
|---|---|---|---|
| 10 s static LODO | LSTM-CUSUM vs LSTM-Shewhart | 0.125 | 0.016 |
| 10 s static forward | LSTM-CUSUM vs CUSUM | 0.062 | 0.016 |

There are 5 tests per run, so after Holm correction the smallest p-value must be below 0.01. **Neither version has a significant result.** The conclusions of `FINAL_SUMMARY.md` are unchanged.

---

## 5. How often the tiny fragments were detected

Each fragment was scored against **140 detectors**: about 25 methods × 7 runs = 174 combinations, minus 34 that could not stay under 1 false alarm per hour. "Next to a main attack" means the alarm was within 10 minutes of a main episode on the same day.

| # | fragment | flows | detected by | alarm next to a main attack |
|---|---|---|---|---|
| 1 | FTP-Patator (Tue) | 1 | **0 / 140** | – |
| 2 | slowloris (Wed 09:01) | 1 | **77 / 140** | 0 of 77 |
| 3 | slowloris (Wed 14:24) | 5 | **1 / 140** | 0 of 1 |
| 4 | Infiltration (Thu) | 2 | **0 / 140** | – |
| 5 | Bot (Fri) | 2 | **35 / 140** | 0 of 35 |
| 6 | PortScan (Fri 13:05) | 7 | **26 / 140** | **26 of 26** |
| 7 | PortScan (Fri 15:03) | 2 | **60 / 140** | **60 of 60** |

The best method of each run catches 1–4 of the 7 fragments.

**Interpretation, with caution:**
- **Fragments #6 and #7 (PortScan).** Every detection was next to a big PortScan. The detector was reacting to the large scan, not the 2–7 flow fragment, so these are **not real detections of tiny attacks**.
- **Fragment #2 (one slowloris flow).** Caught often, but never near a big attack. A single connection cannot change traffic counts, so this is most likely a coincidental alarm, possibly from start-of-day traffic changes around 09:00. *Not verified.*
- **Fragments #1, #3 and #4** are essentially invisible to every method. This is expected: our detectors watch traffic volume, and 1–5 connections do not change it.

So the jump from about 16–17 / 20 to about 19–20 / 27 **overstates** real detection ability. Roughly 2–3 of the extra "detections" in the top runs are side-effects of nearby big attacks or chance alarms.

---

## 6. Conclusions for the report

1. **Our earlier results are reproducible.** An independent rerun on the same machine reproduces all 7 runs exactly on the 20 main episodes.
2. **The method comparison is robust to the scoring choice.** Rankings and winners stay the same when fragments are included.
3. **Main message (unchanged):**
   - The best LSTM detector (LSTM-Shewhart, about 16 / 20 at 1 FA/h) **ties** the best classical detectors (CUSUM / Shiryaev-Roberts on adaptive inputs, 16.3–16.8 / 20).
   - LSTM-Shewhart **holds up forward in time** (16.1 / 20).
   - The 95 % CIs are about ±5 episodes, so no single method is a statistically clear winner.
4. **Tiny attacks (≤ 7 flows) are mostly undetectable** with volume-based features. Any apparent fragment detections are largely caused by nearby big attacks. This is a limitation to state, not a result to claim.
5. **Headline numbers:** use the **20-episode** scores. Mention the 27-episode rescoring as a robustness check.

---

## 7. Where to find things

| what | where |
|---|---|
| this report | `results/cv27/TEAM_REPORT_27_vs_20.md` |
| what each file and column means | [`README_cv27.md`](README_cv27.md) |
| full change log (commands, timings, problems) | [`../../CHANGES_cv27.md`](../../CHANGES_cv27.md) |
| reproduction check | [`REPRODUCTION_CHECK.md`](REPRODUCTION_CHECK.md) |
| per-fragment raw data | `fragment_detections.csv` |
| summaries per run | `summary_<run>_27.md`, `summary_<run>_20.md` |
| saved LSTM models, alarms, statistic streams | `<run>/models/`, `<run>/alarms.npz`, `<run>/stats.npz` |
| earlier (reference) results | `../cv/` |

**To reproduce one run**, from `After Mid Eval/`:
```
.venv/bin/python src/run_cv.py pcap10 static lodo --seeds 5 --threads 3 --episodes all --outdir cv27
.venv/bin/python src/cv_summary.py pcap10_static_lodo --root cv27 --episodes 27
```
