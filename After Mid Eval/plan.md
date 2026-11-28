# After-Mid-Eval Plan — Online Change-Point Detection on Network Traffic

Team: Saumya Vira · Het Selarka · Shrenil Patel · Anish Toshniwal
Everything for the post-mid-eval phase lives in `After Mid Eval/`. Next phase: `plan_next_steps.md`.

---

## 0. What the project asks for (from the project doc)

> Study change-point detection (CUSUM, GLR, …) to detect changes in network traffic caused by attacks.
> Start with simulated data, then real network-security datasets.

**Deliverables**
1. Implementation of change-point detection methods
2. Experiments on simulated **and** real data
3. Analysis of **detection delay** and **false alarms**
4. **Comparison of methods**
5. Final report (+ final presentation)

**TA guidance (chat)**
- ML is allowed **as a baseline to compare against, not as the "upsell"/final method**.
- It is a *study of methods*: if ML wins, **say so and explain why** (supervision, label access, non-causal flow features, per-flow vs per-bin, leakage, etc.).
- Compare against **K-CUSUM (Kernel CUSUM), NUNC, and NEWMA** (EWMA family) at minimum.

**Course guidance (use what we studied, even indirectly)** — see §6 for the mapping.

## 1. What is already done (mid-eval)

- Theory: LLR, KL, CUSUM derivation, Wald/ARL, Lorden/Pollak delays, GLRT, GLR-CUSUM, windowed GLR, Poisson CUSUM/GLR.
- Synthetic experiments 1–16 (`Mid Eval/Synthetic Simulations/`): ARL calibration, delay vs |log FAR|, mismatch, GLR window trade-off, Poisson, trade-off curves (CUSUM vs GLR vs Kernel CUSUM).
- Literature: Xie et al. 2021 survey, Shakhov & Koo 2022, Austin et al. 2023 (NUNC), Flynn & Yoo 2019 (Kernel CUSUM).
- Mid-eval "next steps" slide = the contract for this phase:
  real dataset with causal counts → estimate f0 from benign → model-free references → thresholds from data (false alarms / hour) → compare all methods at equal FAR.

**New papers (not yet read before; now used):**
- Wang, Zhang & Shin 2004 (CPM): **non-parametric CUSUM** on normalised SYN–FIN difference; stateless, robust.
- Tartakovsky et al. 2006: **multichannel (multi-chart) CUSUM**, **non-parametric CUSUM**, **binary-quantised CUSUM**; real flooding data.
- Chen, Hwang & Ku 2007 (DETER): **distributed** change-point detection across domains (CAT) → motivates multi-feature / multi-sensor fusion.

## 2. Data decisions

| Item | Decision | Why |
|---|---|---|
| Dataset | CIC-IDS-2017 (already downloaded). **No new dataset needed.** | 5 days, 14 attack types, benign Monday for f0. Optional later: CSE-CIC-IDS-2018 / UNSW-NB15 for generalisation. |
| Source A | `GeneratedLabelledFlows` CSVs (have Timestamp + Label) | all 5 days, all attacks. Timestamps have **1-minute resolution** (Mon has seconds), 12-h clock w/o AM/PM → hour<8 ⇒ +12. |
| Source B | PCAPs (pcapng) Mon/Thu/Fri | **1-second** packet-level, truly causal counts (packets/s, bytes/s, SYN/s, unique src/dst, SYN–FIN). Tue/Wed PCAPs not downloaded. |
| Observation X_t | vector of counts per bin, computed from flow **start** (A) or packet arrivals (B) | causal: available at time t. Flow duration/bytes are NOT used for the CPD detectors. |
| Time zone | CSV = local (ADT, UTC−3). PCAP = UTC epoch → subtract 3 h. |
| Attack episodes | contiguous labelled bins (gap ≤ 2 bins merged) per attack type | ground-truth onset γ and end. |

**Feature channels (per bin):** n_flows, n_packets, n_bytes, n_syn, n_fin, n_rst, uniq_src_ip, uniq_dst_ip, uniq_dst_port, mean_pkt_len, syn−fin (CPM), frac_small_flows.
Transform: log1p, then standardise using benign reference.

## 3. Methods to implement (`src/detectors.py`)

Every detector: `fit(benign_reference)` → `score_stream(x)` returns statistic S_t; alarm when S_t ≥ h; **reset after alarm** (surveillance mode).

| # | Method | Family | Needs model? | Course link |
|---|---|---|---|---|
| 1 | Shewhart (per-bin LRT / z-test) | single-sample NP | Gaussian | NP lemma, Lec 3–5 |
| 2 | CUSUM-Gauss (designed δ) | parametric | f0,f1 | LRT accumulated, mid-eval |
| 3 | CUSUM-Poisson | parametric | λ0,λ1 | mid-eval |
| 4 | GLR-CUSUM windowed (Gauss / Poisson) | composite H1 | family | GLRT |
| 5 | Shiryaev–Roberts | Bayesian-style | f0,f1 | Bayesian HT, Lec 2–3 |
| 6 | Multivariate GLR / Hotelling (generalised matched filter, prewhitened by C⁻¹) | multichannel | Gaussian, C from benign | **Lec 7 GMF, x̄ᵀC⁻¹x̄**, sufficient statistic |
| 7 | Multi-chart CUSUM (max over channels) | multichannel | per-channel | Tartakovsky 2006 |
| 8 | Non-parametric CUSUM (CPM) | NP-CUSUM | mean only | Wang 2004, Tartakovsky 2006 |
| 9 | Binary-quantised CUSUM | Bernoulli LLR on exceedances | quantile | Tartakovsky 2006, Shakhov&Koo (counting) |
| 10 | EWMA | control chart | mean/var | TA |
| 11 | NEWMA (Keriven et al. 2020, random Fourier features) | model-free | no | **TA** |
| 12 | Kernel CUSUM (Flynn & Yoo) | model-free MMD | no | **TA**, mid-eval |
| 13 | NUNC-Local (Austin et al. 2023) | model-free ECDF | no | **TA**, mid-eval |
| 14 | M-ary attack typing after alarm (min-distance / MAP on post-change mean) | classification | Gaussian | **Lec 8 M known signals** |

**ML baselines (`src/ml_baselines.py`)** — baselines only:
- B1 Unsupervised: Isolation Forest + Autoencoder trained on benign Monday bins → anomaly score, thresholded / CUSUM-ed.
- ~~B2 supervised per-bin RF/HGB, B3 supervised per-flow RF~~ — **removed 2026-11-28** (team decision: no supervised attack classifier; ML = learned benign model + CUSUM, see `plan_next_steps.md`).

## 4. Evaluation protocol (`src/evaluate.py`)

- **Fit** f0 / references on Monday (benign) first part; **calibrate** thresholds on Monday held-out part (+ optionally each day's attack-free warm-up) for target **false alarms per hour**.
- **Test** on Tue–Fri full days in streaming mode with reset after alarm.
- Per episode: detected? (alarm in [γ, end+grace]); **delay = T − γ** (in bins and seconds).
- False alarms: alarms outside episodes(+grace) → **FA/hour** on benign time.
- Sweep thresholds → **delay vs FA/hour** trade-off curves (sequential ROC, Lec 5) → compare at **equal FA/hour** (1/hr, 0.5/hr...).
- Runtime: µs per sample per method (O(1) vs O(w) vs O(w log w)).
- Synthetic: Monte-Carlo ARL0 and CADD with matched ARL0.

## 5. Parts (work packages) — tick as done

- [x] **P0** Folder + plan (this file), ref texts extracted to `_ref_text/`.
- [x] **P1** Data A: parse flow CSVs → per-minute (and per-second for Monday) bin features + episode table. `src/data_flows.py` → `data/bins_flow_60s.parquet`, `data/episodes_60s.csv`.
- [x] **P2** Data B: pcapng scanner (numba) → 1-s packet features Mon/Thu/Fri. `src/data_pcap.py` → `data/bins_pcap_1s.parquet`.
- [x] **P3** EDA: benign f0 check (mean vs var → Poisson? overdispersion, autocorrelation, diurnal drift). Figures in `results/eda/`.
- [x] **P4** Detectors 1–13 implemented + unit tests on synthetic.
- [x] **P5** Synthetic benchmark of all detectors: mean shift, variance shift, shape change, Poisson rate, AR(1) dependent noise, gradual ramp. Matched ARL0. `results/synthetic/`.
- [x] **P6** Real-data benchmark (60-s flows, all attacks) + (1-s PCAP, Thu/Fri attacks). Delay/FA tables, trade-off curves, per-attack heatmap. `results/real/`.
- [x] **P7** ML baselines (B1 unsupervised kept; B2/B3 supervised RF removed 2026-11-28).
- [x] **P8** Attack-type identification (M-ary, Lec 8) using GLR post-change estimate.
- [x] **P9** Analysis: which method for which attack/timescale, issues (see §7). `results/summary.md`.
- [ ] **P10** Final report (LaTeX, reuse mid-eval template) + final PPT.

## 6. Course ↔ project mapping (to state explicitly in report)

| Course topic | Where used |
|---|---|
| Bayesian HT, MAP, min-Pe (Lec 2–3) | Shiryaev–Roberts; MAP attack typing |
| NP lemma, LRT, ROC (Lec 3–5) | Shewhart = per-bin NP test; CUSUM = repeated LRT; delay-vs-FAR curves = sequential ROC |
| Sufficient statistic | Poisson: Σx sufficient for λ → GLR uses running sums; Gaussian: x̄ sufficient |
| Gaussian PDF, multivariate | Multivariate Gaussian f0 from benign (μ0, C) |
| Known signal in WGN / coloured noise, matched filter, prewhitening (Lec 6–7) | Multivariate CUSUM increment (x−μ0)ᵀC⁻¹s − ½sᵀC⁻¹s = **generalised matched filter**; deflection d² = sᵀC⁻¹s predicts delay ≈ 2|log α|/d² |
| M known signals, min-distance receiver (Lec 8) | Which attack? classify post-change mean shift among attack "signatures" |
| Irrelevant data (Lec 6 summary) | Feature selection: channels that do not change under attack add only noise to multivariate GLR |

## 7. Questions the analysis must answer

1. Which method detects **fast, high-rate floods** (DoS Hulk, DDoS, PortScan) fastest at 1 FA/hr? (expect all; CUSUM/GLR ≈ instant)
2. Which handles **low-and-slow** (slowloris, Slowhttptest, Patator, Bot, Web attacks, Infiltration)? (expect multichannel/model-free; many missed by volume features)
3. Effect of **bin size** (1 s vs 60 s) on delay in seconds and FA/hr.
4. Effect of **non-stationarity**: Monday-only calibration vs per-day warm-up. Diurnal drift → false alarms.
5. Effect of **dependence** (autocorrelation) on IID thresholds → calibrate empirically.
6. **Compute cost** per sample.
7. ML vs CPD: accuracy vs causality/label requirements/generalisation to unseen attacks.

## 8. Extra ideas beyond the brief (if time)
- Adaptive f0 (sliding benign estimate) to handle drift; CUSUM on ML anomaly score (hybrid).
- Fusion across channels (Chen 2007 / Tartakovsky multichannel).
- Second dataset for generalisation (CSE-CIC-IDS-2018 subset).
- Interactive dashboard of alarms over a day.

## 9. Log
- 2026-11-28: supervised RF/HGB (per-flow and per-bin) removed from code, results and summary.
- 2026-11-15: plan written; data A unzipped to `data/raw/`.
- 2026-11-15: P1–P9 done. Findings in `results/summary.md`, tables in `results/summary_tables.md`, figures in `results/figures/`.
  - Added a 10-s packet scale (`pcap10`) after 1-s turned out too bursty.
  - Protocol decisions: reset after every alarm; count channels one-sided (up); thresholds calibrated empirically; static (Monday) vs adaptive (rolling median/MAD, 30-min lag) baselines.
  - Key results: 60 s → NUNC 15/20 and CUSUM 10/20 (static) / 13/20 (adaptive) at 1 FA/h; Monday-calibrated thresholds give 2–5 FA/h on other days (drift).

## 10. Remaining work (next parts)
- [ ] **P10a** Final report: reuse the mid-eval LaTeX (`SDET_Mid_Evaluation/report_latex`); new sections = data pipeline, protocol, synthetic, real results, ML (learned benign model + CUSUM) vs classical, issues, recommendation.
- [ ] **P10b** Final PPT: about 15 new slides built from `results/figures/*.png`.
- [ ] Optional: a CUSUM on the AE score with an adaptive baseline (hybrid) at 10 s; a multi-scale detector (1 s for floods + 60 s for slow attacks, OR-fused at a split FA budget).
- [ ] Optional: generalisation on a second dataset (CSE-CIC-IDS-2018, one or two days with flood/brute force) to test generalisation.
- [ ] Optional: refine attack onsets from the PCAP (first attacker packet) to measure delays below a minute.

