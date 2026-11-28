# Results summary — online change-point detection on CIC-IDS-2017

All numbers come from the code in `src/`. The full tables are in `results/summary_tables.md` and the figures in `results/figures/`.
**Protocol.** The benign model f0 is fitted on Monday 08:55–13:30 and thresholds are calibrated on Monday 13:30–17:00. The detectors are then streamed over the full test days with a **reset after every alarm**.
An attack episode counts as detected if an alarm falls between its start and 5 bins after its end. Delay = alarm time − labelled onset (onsets are only known to the minute). Any other alarm is a false alarm (FA), counted per hour of benign traffic.
Two kinds of operating point are reported:
- **frontier / oracle**: the best threshold that keeps FA ≤ x per hour on the test days. This is an upper bound and compares methods fairly at equal FAR, as the mid-eval said we should.
- **Monday-calibrated**: the threshold is set on Monday only. This is what a real deployment would get.

Data: 20 main attack episodes over Tue–Fri at the 60-s flow scale. The 1-s and 10-s packet scales have 12 episodes, because only the Thu and Fri PCAPs are available.

---

> **Post-mid-eval comparison (classical vs LSTM, day-wise CV on all 5 days): see [`FINAL_SUMMARY.md`](../FINAL_SUMMARY.md).** That supersedes the ML section (§4) and the 60-s flow results for the final report (flow60 features contain look-ahead).

## 1. Benign traffic is far from the textbook model (EDA, `results/eda/`)
| Check | 60-s flows | 1-s packets | Consequence |
|---|---|---|---|
| var/mean of counts (Poisson ⇒ 1) | 398 (flows), 1.9·10⁵ (packets) | 2 356 (packets/s) | **Poisson is badly wrong** → CUSUM-Poisson thresholds fail; work in log1p space |
| lag-1 autocorrelation | 0.2–0.65 | 0.4–0.75 | IID ARL formulas (Wald) are invalid → **thresholds must be calibrated empirically** |
| day-to-day level (mean log flows/min) | Mon 6.78 vs Tue–Fri 6.17–6.32 | Mon 4.67 vs Thu 4.02 / Fri 4.24 | **f0 drifts between days** → a Monday-only model is mis-specified |

## 2. Synthetic benchmark (matched ARL0 ≈ 500, `results/synthetic/`)
Mean delay in samples. The full matrix is in `figures/synthetic_cadd_heatmap.png`.
| change | best | CUSUM | GLR | Kernel-CUSUM | NUNC | NEWMA |
|---|---|---|---|---|---|---|
| mean +1 | CUSUM 7.7 / SR 9.0 | 7.7 | 9.7 | 26 | 89 (25 % miss) | 55 (11 % miss) |
| mean +0.5 | CUSUM 24.5 | 24.5 | 41 | 133 | 193 | 209 |
| variance ×4 | MV-GLR 7.2, GLR 7.9, Shewhart 8.4 | 12.8 | 7.9 | 37 | 88 | 54 |
| shape (same mean & var) | **Kernel-CUSUM 145 (2 % miss)** | 264 (46 % miss) | 251 (78 % miss) | 145 | 204 (9 % miss) | 206 (21 % miss) |
| AR(1) ρ=0.7, mean +1 | MV-GLR 30, CUSUM 31, K-CUSUM 31 | 31 | 34 | 31 | 245 (60 % miss) | 211 |
| 5-dim, one channel +1 | CUSUM 10.9 (multi-chart) | 10.9 | 12.7 | 102 | 148 | 104 |

**Takeaway.** This matches the theory from mid-eval. When the change really is a mean shift, likelihood-based methods (CUSUM, Shiryaev–Roberts, GLR) are 3–20× faster than the model-free ones. Model-free methods earn their cost only when the change is not in the mean; Kernel-CUSUM is the only one that reliably catches a pure shape change. NUNC-Local and NEWMA have a finite memory, so a slow or weak change can slip through their window (misses).

## 3. Real data — which methods work (60-s flow bins, 20 episodes)
Episodes detected while keeping ≤ 1 FA/h (frontier). Median delay in minutes. "Mon-cal" is the FA rate actually seen on the test days when the threshold was calibrated on Monday for 1/h.

| method | static f0: det (delay) | Mon-cal FA/h | adaptive baseline: det (delay) | Mon-cal FA/h |
|---|---|---|---|---|
| **NUNC-Local** | **15** (9) | 1.12 | 13 (6) | 0.88 |
| Binary-quantised CUSUM | 12 (3) | 1.80 | 13 (8) | 0.15 |
| NP-CUSUM (adaptive mean) | 11 (9) | 0.10 | 9 (10) | 0.44 |
| CUSUM (multi-chart, δ=1) | 10 (3) | 2.92 | **13 (5)** | 0.73 |
| Shiryaev–Roberts | 10 (2.5) | 2.43 | 13 (5) | 0.73 |
| NEWMA | 10 (2) | 5.06 | 8 (2.5) | 0.58 |
| Kernel-CUSUM | 9 (7) | 0.73 | 12 (7.5) | 0.34 |
| GLR-CUSUM (window 30) | 8 (2) | 2.48 | 6 (3) | 2.04 |
| MV-GLR / generalised matched filter | 8 (**1.5**) | 2.04 | 7 (4) | 1.46 |
| EWMA | 8 (2) | 2.73 | 7 (2) | 1.65 |
| Shewhart (per-bin NP test) | 6 (1) | 1.75 | 3 (1) | 1.85 |
| CUSUM-Poisson | 5 (1) | 1.90 | 2 (35) | 1.80 |
| *ML: Autoencoder + CUSUM* | *11 (5)* | *2.24* | – | – |
| *ML: Isolation Forest* | *1* | *11.0* | – | – |

Per attack type at 60-s, FA ≤ 1/h (see `summary_tables.md` for every method):
| attack group (examples) | who catches it | typical delay |
|---|---|---|
| **High-rate floods** (DoS Hulk, DDoS, GoldenEye) | almost everyone; short-memory methods are fastest (Shewhart, MV-GLR, GLR, EWMA, CUSUM-Poisson) | 0–2 min |
| **Port scan** (6 bursts, 3–9 min each) | CUSUM / SR / GLR / EWMA / MV-GLR (3 of 5 bursts); bursts with < 250 flows are missed | ~1 min |
| **Brute force** (FTP/SSH-Patator, Web-BF; ~1 h long) | accumulating detectors: Binary-CUSUM, NUNC, CUSUM, SR | 3–10 min |
| **Slow DoS** (slowloris, Slowhttptest) | NUNC (both), CUSUM-family with adaptive baseline | 6–22 min |
| **Stealthy** (Bot, Infiltration, Heartbleed, SQLi) | sometimes NUNC, Binary-CUSUM, Kernel-CUSUM; with 2–36 attack flows these "detections" are weak evidence | 5–30+ min |
| Web XSS / SQLi | essentially undetectable from traffic counts | – |

### Time scale ("which methods for which timings")
Share of Thu+Fri episodes detected at FA ≤ 1/h (best of static/adaptive) — `figures/scale_comparison.png`:
| method | 60 s | 10 s | 1 s |
|---|---|---|---|
| CUSUM | 0.58 | 0.58 | **0.67** |
| Kernel-CUSUM | 0.50 | **0.67** | 0.58 |
| NUNC-Local | **0.67** | 0.25 | 0.33 |
| GLR-CUSUM | 0.50 | 0.58 | 0.33 |
| EWMA | 0.50 | 0.58 | 0.08 |
| NEWMA | 0.50 | 0.25 | 0.00 |
| Shewhart | 0.42 | 0.42 | 0.42 |

- **1-s bins** give the best time resolution, but benign traffic at that scale is very bursty and strongly autocorrelated. A budget of 1 FA/h means a run length of 3 600 samples, so thresholds go up and delays in seconds do not shrink. Only the cumulative detectors (CUSUM, Kernel-CUSUM, NP- and Binary-CUSUM) **with the adaptive baseline** still work (CUSUM 8/12, median 3 min). The windowed or forgetting methods (NUNC, NEWMA, EWMA) collapse.
- **10-s bins** are a good compromise for GLR, EWMA and Kernel-CUSUM.
- **60-s bins** are best for NUNC and for keeping false alarms under control. Floods are still caught within 1–2 bins.
- **Rule of thumb:** match the window or memory of the detector to the duration of the attack. Short, intense attacks suit memoryless or short-window tests (Shewhart, GLR, MV-GLR). Long, weak attacks need accumulation (CUSUM / SR / Binary-CUSUM) or a long ECDF window (NUNC).

## 4. ML baselines (per TA: a baseline, not the final method)
The supervised Random Forest / gradient-boosting baselines were **removed** (decision 2026-11-28): with
~20 attack episodes, mostly one per type, a supervised attack classifier can only memorise the attacks it
was trained on. The ML side of the comparison is now unsupervised: models learn **benign** traffic only and
feed a CUSUM (see `plan_next_steps.md`, LSTM forecaster + CUSUM).

| setting | result |
|---|---|
| Per-bin unsupervised (Isolation Forest, Autoencoder) | IF: 1/20; AE: 8/20; **AE + CUSUM on its score: 11/20**. CUSUM accumulation helps ML scores too |

**Takeaway.** An ML anomaly score fed into a CUSUM (AE + CUSUM) beats the raw ML score: the classical
accumulation step adds value even on top of a learned model.

## 5. Course methods applied (beyond CUSUM / GLR)
- **NP lemma / per-bin LRT (Lec 3–5)** → Shewhart. Fastest on floods but weakest overall: no memory, so no evidence builds up.
- **ROC (Lec 5)** → the detection-vs-FA/h trade-off curves are a sequential ROC.
- **Bayesian (Lec 2–3)** → Shiryaev–Roberts behaves almost exactly like CUSUM (equal on real data, ±10 % on synthetic).
- **Known signal in coloured noise, prewhitening, GMF (Lec 6–7)** → MV-GLR prewhitens with C^{-1/2} from benign data. It has the shortest delays on floods (median 1.5 min) and is the best on variance changes (synthetic), but it gives more FAs than multi-chart CUSUM because the whitened norm also reacts to benign shifts in correlation.
- **Irrelevant data (Lec 6)** → monitoring count channels in the "decrease" direction (irrelevant to attacks that add traffic) only produced false alarms. Making those channels one-sided raised CUSUM from 2/20 to 10/20 episodes at 1 FA/h.
- **M known signals, min-distance receiver (Lec 8)** → attack typing after the alarm (`results/attack_typing/`). The sufficient statistic is the post-change window mean. Leave-one-episode-out accuracy: min-distance 43 %, LDA/MAP 32 % (6 classes, chance 17 %). Floods and scans look alike, and benign surges look like "stealthy" attacks, which is the creator-surge-vs-attack problem from mid-eval. Volume features cannot reliably tell attack types apart.
- **Sufficient statistic** → GLR uses prefix sums; NUNC uses ECDF counts.

## 6. Design-parameter sensitivity (60 s, `flow60_static_sens`)
- CUSUM δ: 0.5 → 11 episodes, median 5 min; 1 → 10, 3 min; 2 → 9, 2 min; 3 → 8, 1.5 min. Smaller δ finds more episodes but more slowly, which is the classic mismatch trade-off.
- GLR window 5–60: 7–9 episodes; it is barely sensitive (estimating the shift makes it robust, as mid-eval found).
- NUNC W: 10 → 11, 30 → 15, 60 → 7. There is a sweet spot; a long window blends pre- and post-change data.
- NEWMA forgetting factors: 0.5/0.1 → 5, 0.2/0.05 → 10, 0.1/0.02 → 10.

## 7. Cost (µs per sample, 13 channels, `figures/runtime.png`)
CUSUM / SR / NP-CUSUM / Binary-CUSUM / EWMA / Shewhart ≈ 0.1–1 · GLR & MV-GLR ≈ 2–9 (O(w)) · Kernel-CUSUM ≈ 5–23 · NEWMA ≈ 13–25 · **NUNC ≈ 300–1 600** (O(W·K) per channel) · Isolation Forest ≈ 60–330.

## 8. Issues found (to put in the report)
1. **f0 drifts between days**, so Monday calibration does not transfer. Thresholds set for 1 FA/h on Monday gave 2–5 FA/h on Tue–Fri (static). At 1-s scale memoryless tests gave up to 150 FA/h. A rolling, lagged baseline (median/MAD, 30-min lag, 2-h window) fixes most of this (0.1–2 FA/h). The cost: an attack longer than the lag gets absorbed into the baseline.
2. **Dependence and overdispersion** make IID theory (Wald ARL, Poisson LLR) unusable for picking thresholds. Calibrate empirically.
3. **Direction matters.** Two-sided charts on counts alarm on quiet periods (start of day, lunch). Monitor counts upward only; keep ratios two-sided.
4. **Label precision.** CSV timestamps are to the minute and attack labels are noisy (episodes of 1–2 flows). Sub-minute delays are not measurable from the labels, even with 1-s PCAP bins.
5. **Causality.** CIC flow features (duration, totals) are known only when a flow ends. Our CPD features use only flow starts or packet arrivals; ML on flow features is not real-time.
6. **Detectability ceiling.** Infiltration (36 flows), Heartbleed (11), SQLi (21) and XSS barely change traffic volume. No volume-based detector can catch them reliably; that needs payload or host features.
7. **NUNC cost** is two to three orders of magnitude above CUSUM, which matters at 1-s resolution.
8. **Kernel-CUSUM's δ** is hard to set: too small and the statistic drifts upward under benign drift (see `paths_wednesday_flow60.png`), too large and weak changes are missed.

## 9. Recommendation (one paragraph for the conclusion)
No single method wins everywhere.
- For a **real-time, label-free monitor**, use a multi-channel, one-sided **CUSUM (or Shiryaev–Roberts) on log-counts with an adaptive (rolling) baseline**, calibrated empirically for false alarms per hour. It is the most consistent method across 1-s, 10-s and 60-s scales, costs under 1 µs per sample, and is within reach of the best method everywhere.
- Add **GLR / MV-GLR** for fast confirmation of large floods.
- Add **NUNC or Kernel-CUSUM at a coarse (60-s) scale** as a model-free second opinion for low-and-slow and shape changes.
- ML belongs in the comparison as a learned model of benign traffic whose score feeds a CUSUM (AE + CUSUM now; LSTM forecaster + CUSUM next).
