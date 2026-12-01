# Next-Steps Plan — Forecast-Residual Detectors, BOCPD, and Full-Week PCAP Data

Team: Saumya Vira · Het Selarka · Shrenil Patel · Anish Toshniwal
Builds on `plan.md` (P0–P9 done). This file covers the work **before** the final report (old P10).

---

## 0. Why this phase

Two problems found in P3/P6 limit every current result:

1. **Dependence.** Benign bins are autocorrelated (lag-1 ρ ≈ 0.2–0.75). An IID detector sees a long benign
   excursion as many pieces of evidence, so thresholds from IID theory fail and Monday-calibrated
   thresholds give 2–5 FA/h on Tue–Fri.
2. **Data coverage.** The 1-s / 10-s scales cover only Thu + Fri (12 of 20 episodes), and the
   threshold is calibrated on 3.5 h of Monday. At 1 FA/h that is ~3–4 alarm events: a noisy threshold.

This phase adds three detectors that model the time structure instead of ignoring it, and more data:

| # | Addition | Role in the study |
|---|---|---|
| N1 | Process Tue/Wed PCAPs | 1-s / 10-s scales go from 12 → 20 episodes; more benign hours to train/calibrate |
| N2 | **AR-residual CUSUM** | classical fix for dependence; exact CUSUM under an AR model; course link (prewhitening) |
| N3 | **LSTM forecaster + CUSUM (10 s)** | the "time-series ML" baseline the TA asked for |
| N4 | **BOCPD** (Adams & MacKay 2007) | Bayesian online change detection; link to Shiryaev / Bayesian HT |

---

## 1. How the methods work

### 1.1 Common idea: forecast, then detect on the surprise

All three replace "is x_t unusual?" with "is x_t unusual **given the recent past**?".

```
x_1..x_{t-1}  →  forecaster  →  x̂_t, σ̂_t   (predicted normal value and its uncertainty)
                                    ↓
                     r_t = (x_t − x̂_t) / σ̂_t   (innovation / standardised residual)
                                    ↓
                  CUSUM / GLR / SR on r_t  →  alarm when W_t ≥ h
```

If the forecaster captures benign behaviour, r_t is close to **white** N(0, 1) noise, so the IID
theory from mid-eval (Wald ARL, |log α|/D delay law) applies again. An attack makes x_t larger than
the forecast for many bins in a row, so r_t gets a positive mean and CUSUM accumulates it.

### 1.2 AR-residual CUSUM (N2)

Per channel j (standardised log-count z_t), fit on benign data:

  z_t = a_1 z_{t−1} + … + a_p z_{t−p} + e_t,   e_t ~ N(0, σ_e²)

- Forecast ẑ_t = Σ a_i z_{t−i}; residual e_t = z_t − ẑ_t. This is **causal**: it uses only past bins.
- **It is the exact CUSUM for a dependent model, not a heuristic.** Under the AR model, the
  conditional density of z_t given the past is N(ẑ_t, σ_e²). A level shift Δ starting at γ makes the
  conditional mean ẑ_t + θ with θ = Δ(1 − Σa_i) once t ≥ γ + p. So the per-sample LLR is

    ℓ_t = (θ/σ_e²)(e_t − θ/2),   W_t = max(0, W_{t−1} + ℓ_t)

  which is the mid-eval Gaussian CUSUM applied to the residuals.
- **Information per sample.** D = θ²/(2σ_e²) = Δ²(1 − A)²/(2σ_e²), with A = Σa_i. For AR(1) with ρ = 0.7
  and unit variance: D = Δ²(1−ρ)/(2(1+ρ)) ≈ 0.088 Δ², about **5.7× less** than the IID value Δ²/2.
  Correlated samples repeat information. This explains the synthetic P5 result (AR(1) ρ = 0.7: delay
  ≈ 30 vs 7.7 for IID). It is a real cost of dependence, not a detector flaw.
- **Expected gain.** Thresholds become predictable (calibration transfers better). Delays may get
  *longer* than the miscalibrated IID CUSUM, but now at an honest FA rate.
- **Limit.** AR fixes the dependence part of the FA problem, not the **day-to-day level drift**. That
  is handled by the adaptive baseline, so the main variant to test is **adaptive baseline + AR whitening**.
- **Multichannel extension (optional).** A VAR(p) followed by C_e^{−1/2} on the residual vector gives
  joint temporal and spatial whitening, i.e. the MV-GLR / generalised matched filter on innovations.
- **Course link.** Lec 6–7, detection in coloured noise: prewhiten, then use the matched filter. The
  AR inverse filter *is* the whitening filter, and the residuals are the innovations.

### 1.3 LSTM forecaster + CUSUM (N3)

The same structure as N2 with a nonlinear predictor:

- Input: last L = 60 bins (10 min at 10 s) of the 13 standardised channels, plus time-of-day (sin/cos).
- Output per channel: mean μ̂_t and log-variance log σ̂_t², trained with Gaussian negative
  log-likelihood. This gives r_t = (x_t − μ̂_t)/σ̂_t, so bursty periods get wider σ̂ and fewer FAs.
- Model: 1-layer LSTM or GRU, 32–64 hidden units (~10–20 k parameters). Kept small on purpose: the
  benign 10-s data is only ~14 k bins.
- Detector: multi-chart one-sided CUSUM on r_t (reuse `_cusum`), or `ScoreCusum` on Σ_j r_{t,j}².
- Training: **benign bins only**. The loss is masked on attack windows (+ grace) so the model never
  learns to predict attacks. Uses **leave-one-day-out**: train on the other days' benign bins, test on
  the held-out day (5 small models, CPU is fine).
- It must beat **AR on the same inputs** to justify itself. If it doesn't, that is a valid finding
  ("dependence is mostly linear; ML adds cost, not information").
- **Known risk: absorption.** After onset, the model sees attack values as input and starts
  predicting them, so r_t shrinks. AR has the same issue. Mitigation to try: while W_t > 0, feed the
  model its own forecast instead of the observation ("frozen input").

### 1.4 BOCPD — Bayesian Online Change-Point Detection (N4)

Tracks the **run length** r_t = time since the last change, with a posterior over it:

- Prior: a change happens at each step with hazard H = 1/λ (λ = expected gap between changes).
- Each run length r has its own segment model: Normal–Inverse-Gamma posterior on the last r points,
  with a Student-t predictive π(x_t | r).
- Recursion per step:
  - growth: P(r_t = r+1) ∝ P(r_{t−1} = r) · π(x_t | r) · (1 − H)
  - change: P(r_t = 0) ∝ Σ_r P(r_{t−1} = r) · π(x_t | r) · H
  - then normalise and update the NIG parameters (conjugate, O(1) each).
- Alarm statistic: S_t = P(r_t ≤ k | x_{1:t}), the posterior probability that a change happened in
  the last k bins (k ≈ 3–5). P(r_t = 0) alone is not usable: after normalisation it always equals H.
- Cost: O(R_max) per step with run lengths truncated at R_max (e.g. 300–500).
- Multichannel: one shared run length, product of per-channel predictives (assumes independence).
  Run it on whitened or AR-residual inputs so that assumption is closer to true.
- **Course link.** Bayesian HT (Lec 2–3). It is the unknown-parameter relative of the Shiryaev
  statistic from Paper 1 (Xie et al.); the hazard plays the role of the geometric prior ρ.
- **Caveat.** BOCPD detects *any* change, including benign level shifts (lunch, end of day). Expect a
  higher FA rate unless it runs on adaptive/AR-normalised inputs or uses an informative benign prior.

---

## 2. Work packages

### N0 — Environment (do first)
- [x] venv `.venv/` (Python 3.12, via `uv`): numpy, pandas, pyarrow, scipy, scikit-learn, matplotlib,
      numba 0.68, joblib, tabulate, statsmodels, torch 2.15 (CPU). Run scripts as `.venv/bin/python src/<script>.py`.
- [ ] Smoke test: `python src/synthetic.py` runs and reproduces `results/synthetic/synthetic_benchmark.csv`.
- [x] Windows path in `plan.md` replaced.
- [x] Supervised RF / HGB removed (code, results, summary). `summary_tables.md` and figures regenerated.

### N1 — Tue/Wed PCAP processing
- [x] **Fix the filename bug** in `src/data_pcap.py:116`. It builds `{day}-WorkingHours.pcap`, but the
      file is `Wednesday-workingHours.pcap`. Use a case-insensitive glob `f"{day}-*orkingHours.pcap"`.
- [x] **Careful:** `main()` writes `bins_pcap_1s.parquet` from *only* the days passed in. Always pass all
      five: `python src/data_pcap.py Monday Tuesday Wednesday Thursday Friday`. Mon/Thu/Fri reuse the
      cached `pkts_*.npz`; Tue/Wed are scanned fresh (11 + 13.4 GB, checksums already verified).
- [x] **Add the missing 10-s builder.** (`main()` now writes 1-s and 10-s.) `bins_pcap_10s.parquet` exists but no script creates it.
      Add `--width` to `data_pcap.py` (or `make_bins.py`) calling `bin_day(day, d, width=10)`.
      Do not sum the 1-s bins: the `uniq_*` counts are not additive.
- [x] Update `SCALES` in `src/common.py`: `pcap1` / `pcap10` `test_days` → Tue–Fri.
- [x] Sanity checks (rebuilt Mon/Thu/Fri bins identical to the old ones; Hulk SYN spike 10:42–10:44; FTP-Patator rise 09:16–09:18; 20 episodes at every scale):
  - (a) Packet totals per day.
  - (b) The UTC−3 offset lines up with labels: Wed DoS Hulk spike at 10:43, Tue FTP-Patator at 09:17.
  - (c) `load_episodes("pcap1")` returns 20 main episodes.
- [x] pcap10 re-run (old 12-episode results kept in `results/real/_12ep_ThuFri/`). pcap1 re-run in progress.
- [ ] (was) Re-run the existing benchmark: `python src/run_real.py pcap1` and `pcap10`. This is the new
      baseline at 20 episodes; keep the old 12-episode results for reference.
- Output: updated `data/bins_pcap_{1,10}s.parquet`, `results/real/pcap{1,10}_*` (20 episodes).

### N2 — AR-residual detectors
- [x] `src/forecast.py`: class `ARWhitener` (BIC order, zero pre-history; unit-tested on AR(1): recovers ρ, residual ACF ≈ 0).
  - `fit(Xref, p_max)`: per-channel AR order by AIC/BIC (p ≤ 5 at 60 s, ≤ 30 at 10 s, ≤ 60 at 1 s),
    least-squares coefficients, residual σ_e.
  - `transform(X)` → standardised residuals. Causal, warm-started from the reference tail.
- [x] Wrapper `Prewhitened(det, whitener)` (in `forecast.py`), plus `check_causal()`: `fit` whitens Xref then fits `det`;
      `statistic` whitens X then calls `det.statistic`. Gives **AR-CUSUM, AR-SR and AR-GLR** for free.
- [x] Diagnostics `src/ar_diagnostics.py` → `results/ar/` (flow60, pcap10 done; pcap1 running). Finding: lag-1 ACF 0.38→0.01 (60 s), 0.53→−0.04 (10 s), but Ljung–Box still rejects at 10 s and residual sd on test days ≈ 1.3–1.4; info ratio vs IID 0.06–0.24.
- [ ] (remaining) Diagnostics:
  - Residual ACF and Ljung–Box test: are the residuals white?
  - Wald-predicted ARL₀ vs measured ARL₀ on held-out Monday. Does IID theory work again after whitening?
- [ ] Variants to run, at all three scales:
  - static
  - adaptive
  - **adaptive + AR** (expected best)
  - optional: VAR + C^{−1/2}
- Done when: AR rows appear in `operating_points.csv` for flow60 / pcap10 / pcap1.

### N3 — LSTM forecaster + CUSUM (10 s)
- [x] `src/lstm_forecast.py` (`LSTMWhitener`, regimes `monday` / `lodo`; no time-of-day input, same as AR; unit-tested on AR(1): residual sd ≈ 1, ACF ≈ 0.02, causal):
  - Dataset of (60-bin window → next bin), with an attack mask from `load_episodes`.
  - Gaussian-NLL training, early stopping on a benign validation slice.
  - Fixed seeds; save `state_dict` per held-out day.
- [x] Detectors = `Prewhitened(det, LSTMWhitener)` → LSTM-CUSUM / -SR / -GLR / -Shewhart (raw threshold ablation). It needs a `set_day(day)` hook so each test day uses the
      model that never saw it; `run_real.py` already calls `set_day`.
- [x] Baselines on identical inputs: AR (N2) and the existing autoencoder (+CUSUM).
- [x] 1-s and 60-s versions run (`results/cv/pcap1_static_lodo`, `pcap60_*_lodo`). Frozen-input variant not done.
- [x] Report: `FINAL_SUMMARY.md` (train-calibrated instead of Monday-calibrated thresholds).

### N4 — BOCPD
- [x] `_bocpd` numba kernel + `BOCPD` class in `detectors.py` (starts in a seeded long benign run, tight variance prior, k = 50 at 10 s, direction gate): NIG-Student-t, constant hazard, truncation R_max, log-space.
- [x] Unit test on synthetic data (1-sd shift: delay close to oracle CUSUM; causal).
- [ ] (remaining) Unit test on synthetic data: the posterior run length drops at the change. Compare with
      Shiryaev–Roberts at matched ARL₀ in `synthetic.py`.
- [x] Real data on adaptive and AR-residual inputs (BOCPD, AR-BOCPD in every CV run). Sweep not done: Sweep λ ∈ {100, 500, 2000} bins and k ∈ {3, 5, 10}
      (add to `run_sensitivity.py`).

### N5 — Calibration protocol upgrade
- [x] (done as train-day calibration in `run_cv.py`: 20 % rotating chunk of each training day, 10-min embargo) Add a calibration mode **"benign-LODO"**: for test day d, calibrate h on the attack-free hours
      of all *other* days (~25–30 h instead of 3.5 h). Report it next to "monday" and "oracle-test".
- [x] Note in the report that this uses the labels only to find benign hours, never attack content.

### N6 — Comparison: ML detector vs classical detectors
Full protocol in **§6**. Code: `src/run_compare.py` (regimes R1/R2, `LODO` wrapper refits any classical detector on other days' benign bins) and `src/compare_summary.py` (C1 tables + C5 McNemar). Short version:
- [x] Superseded by `src/run_cv.py` (day-wise + forward CV) → `results/cv/`.
- [x] Main table at 10 s, then 60 s and 1 s, bootstrap CIs, McNemar. **Synthetic sanity check (H1) not run.**
- [ ] Update `results/summary.md` (§3 tables, §4 ML, §8 issues, §9 recommendation).

### N7 — Final report and PPT (old P10)
- [ ] New sections:
  - data pipeline
  - protocol
  - dependence and prewhitening (theory from §1.2, including the 5.7× information loss)
  - forecast-residual detectors
  - BOCPD
  - ML vs CPD
  - recommendation

---

## 3. Questions this phase must answer

1. Are AR residuals white enough that Wald's ARL formula predicts the measured ARL₀?
2. Does AR whitening bring Monday-calibrated FA/h closer to the target (1/h) on Tue–Fri?
   Is drift (adaptive) or dependence (AR) the larger cause of the excess FAs?
3. How much detection delay does honest whitening cost? Compare with the D(1−A)² prediction.
4. Does the LSTM beat AR on the same data? If not, why (small data, mostly linear dependence)?
5. Does BOCPD add anything over Shiryaev–Roberts / CUSUM, given that it also flags benign changes?
6. With 20 episodes at 1 s / 10 s, do the time-scale conclusions from `summary.md` §3 still hold?
7. Does benign-LODO calibration make the realistic FA/h match the target?

## 4. Risks

| Risk | Mitigation |
|---|---|
| Forecasters absorb a long attack (residual mean → θ, or → 0 with drift adaptation) | frozen-input variant; report delay per attack duration |
| LSTM overfits ~14 k benign bins | tiny model, early stopping, LODO, compare to AR |
| Tue/Wed scan memory (13.4 GB file, 15 GB RAM) | the scanner is memmap-based; close other jobs; the npz per day ≈ 250–300 MB |
| BOCPD false alarms on benign level shifts | run on adaptive/AR inputs; tune λ, k; report honestly |
| Benign-LODO uses label information | state clearly; keep "monday" calibration as the strict baseline |

## 5. Decisions needed from the team

- [ ] Is benign-LODO calibration acceptable for the report, or only as an extra column?
- [ ] LSTM at 10 s only, or also 1 s?
- [ ] BOCPD in the main comparison or as an appendix?

## 6. Comparison plan — LSTM-CUSUM vs classical detectors

**Question.** With everything else held equal, does a *learned* model of benign traffic (LSTM) detect
attacks better than *hand-specified* models (IID Gaussian, Poisson, AR, model-free references)?
The ML model does **not** classify attacks: it learns f₀, and every method makes its decision with a
sequential test at a matched false-alarm rate. **No supervised attack classifier is used.**

### 6.1 Contestants

| Group | Detectors | Model of benign traffic |
|---|---|---|
| Classical, IID | Shewhart, CUSUM (Gauss), CUSUM-Poisson, GLR-CUSUM, MV-GLR, Shiryaev–Roberts, EWMA | IID Gaussian / Poisson |
| Classical, non-parametric | NP-CUSUM, Binary-CUSUM, Kernel-CUSUM, NUNC-Local, NEWMA | none (empirical reference) |
| Classical, dependent | **AR-CUSUM, AR-SR, AR-GLR** (N2) | linear AR(p) |
| Classical, Bayesian | **BOCPD** (N4) | NIG / Student-t segments |
| **ML (main)** | **LSTM forecaster + CUSUM** (N3) | learned nonlinear p(x_t \| past) |
| ML, ablations | LSTM residual thresholded directly (no CUSUM) · AE + CUSUM · AE alone · IF + CUSUM | learned |

### 6.2 Fairness rules (every contestant, every run)

1. **Same inputs.** The same 13 channels, the same `transform()` (log1p), the same bins, and the same
   static/adaptive normalisation option.
2. **Same benign training data.** Whatever a method learns (μ₀/C, AR coefficients, LSTM weights,
   kernel/ECDF references) comes only from benign bins. Two regimes, applied to *all* methods:
   - **R1 Monday-only:** fit on Monday's first 55% (the current protocol).
   - **R2 benign-LODO:** fit on attack-free hours of the other 4 days, test on the held-out day.
     The classical references are refit the same way, so the LSTM's edge cannot be "it saw more data".
3. **Causal.** Run `check_causal()` on every detector: changing samples after t leaves S_{≤t} unchanged.
4. **Same alarm protocol.** Reset after each alarm; the same `cooldown`, `grace`, `pre_tol` per scale
   (`SCALES` in `common.py`).
5. **Equal false-alarm rate.** Compare at FA ≤ {0.5, 1, 2}/h, never at equal thresholds. Three
   calibration modes: `oracle-test` (upper bound), `monday` (strict), `benign-LODO` (realistic).
6. **Equal tuning budget.** Each method gets a small fixed grid (2–4 settings of its main
   hyperparameter, chosen on benign validation data only), and all grids are reported. The LSTM
   does not get more tuning than the classical methods.

### 6.3 Metrics

| Metric | Why |
|---|---|
| Episodes detected (of 20) at FA ≤ 0.5 / 1 / 2 per hour | main score |
| Median and mean delay (s) of detected episodes | speed |
| Realised FA/h under `monday` and `benign-LODO` calibration | does calibration transfer? |
| Per attack group: floods, scans, brute force, slow DoS, stealthy | which method for which attack |
| Trade-off curve + partial area over FA ∈ [0.1, 2]/h | whole curve, not one point |
| µs/sample (inference) and training time | cost |
| Residual ACF / Ljung–Box (AR, LSTM) | is the learned f₀ really white? |

### 6.4 Experiments

- **C1 — main table, 10 s, R1 and R2.** Every contestant, 20 episodes (needs N1).
- **C2 — all scales.** 60 s (LSTM optional, little data), 10 s, 1 s (LSTM optional).
- **C3 — synthetic sanity check** (`synthetic.py`, matched ARL₀ ≈ 500):
  - IID mean shift: theory says oracle CUSUM is optimal (Moustakides), so the LSTM should *not* win.
  - AR(1) ρ = 0.7: AR-CUSUM is the exact CUSUM; the LSTM should at best match it.
  - **New nonlinear benign process** (Markov-switching bursty traffic, or AR with heteroscedastic
    noise): the only case where the LSTM *should* win.
  - If these three expectations don't hold, there is a bug, not a finding.
- **C4 — ablations (10 s):**
  - LSTM + CUSUM vs LSTM raw threshold (what the classical accumulation adds)
  - mean-only vs mean+variance output
  - teacher-forced vs frozen input
  - static vs adaptive inputs
  - LSTM vs AR on identical inputs
- **C5 — uncertainty.** With 20 episodes, a difference of 1–2 detections is noise.
  - Bootstrap by resampling days and episodes (1,000×) for CIs on detection count and median delay.
  - Paired McNemar test on per-episode detected/missed: LSTM-CUSUM vs the best classical method.
  - LSTM over 5 seeds, reported as mean ± sd.

### 6.5 Outputs (`results/compare/`)

- `C1_main_10s.csv`, `C2_scales.csv`, `C3_synthetic.csv`, `C4_ablation.csv`, `C5_bootstrap.csv`
- Figures:
  - trade-off curves (LSTM-CUSUM vs the top 4 classical methods)
  - per-episode delay heatmap (method × episode)
  - residual ACF before/after whitening
  - runtime vs detections scatter
- A section in `results/summary.md`: "ML vs classical — when does a learned f₀ help?"

### 6.6 Hypotheses (state in the report, then accept or reject)

- **H1.** Synthetic IID: no ML gain. Synthetic nonlinear: ML gain.
- **H2.** Real 10 s: LSTM-CUSUM ≥ AR-CUSUM ≥ IID CUSUM in detections at 1 FA/h.
- **H3.** LSTM + CUSUM > LSTM raw threshold, i.e. the classical sequential test adds value on top of ML.
- **H4.** Forecast-residual methods (AR, LSTM) have realised FA/h closer to target under `monday` calibration.
- **H5.** No method wins every attack group; stealthy attacks stay undetected by every volume-based method.

Whatever the outcome, it is reported. If the LSTM ties AR, the conclusion is "benign dependence is
mostly linear; the learned model adds cost, not information".

## 7. Log
- 2026-11-28: plan written. Checked: Tue/Wed PCAPs present, MD5 verified; all CSVs already unzipped;
  `After Mid Eval.zip` fully extracted. Found: the Wednesday filename bug in `data_pcap.py`, no
  10-s bin builder script, and no numba/torch in the system Python.
- 2026-11-28: decision: supervised RF/HGB removed; the ML contestant is LSTM forecaster + CUSUM.
  Added §6 comparison plan. venv created (N0).
- 2026-11-28: all CV runs finished (10 s static/adaptive × day-wise/forward, 60 s static/adaptive
  day-wise, 1 s static day-wise; every split and causality check passed). `cv_summary.py` fixed to
  mark unreachable FA/h points as n/r (no optimistic extrapolation), lower bounds as ≥, and paired
  tests at matched FA/h ≤ 1. Final write-up: `FINAL_SUMMARY.md`. Open: H1 synthetic
  LSTM test, BOCPD sweep, frozen-input variant, PPT (N7).
- 2026-12-01: 27-episode rescoring (`PROMPT_rescore_27_episodes.md`, branch `cv27-all-episodes`, not
  committed): all 7 CV runs rerun with `run_cv.py --episodes all --outdir cv27` (2026-11-30 17:48 →
  2026-12-01 01:49), scoring all 27 labelled episodes (20 main + 7 fragments); oracle included.
  Every run reproduces the 20-episode reference (deterministic methods identical, torch within
  tolerance). Outputs: `results/cv27/` (guide: `results/cv27/README_cv27.md`; change log:
  `CHANGES_cv27.md`).
