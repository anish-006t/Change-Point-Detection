# Classical change-point detectors vs an ML (LSTM) detector — final results

CIC-IDS-2017, all five days (Mon–Fri), 20 attack episodes on the test days. Every number below
comes from `results/cv/<run>/` and the per-run summaries `results/cv/summary_<run>.md`
(script: `src/cv_summary.py`; runner: `src/run_cv.py`).

## What we did in this phase, and where we stand

**What we did.**
- Extended the data to the whole week. We processed the Tuesday and Wednesday packet captures, so
  all five days are now turned into causal packet-count streams at 1 s, 10 s and 60 s.
- Dropped the supervised random forest.
- Built an ML detector that keeps the classical decision theory. An LSTM learns what *normal*
  traffic looks like (trained on benign data only), and its "surprise" signal is fed into the same
  sequential tests as before: CUSUM, Shiryaev–Roberts, GLR and Shewhart.
- Added two new classical contestants: AR-whitened detectors and Bayesian online change-point
  detection (BOCPD).
- Checked for data leakage and fixed what we found. A naive random 80:20 split of time bins leaks,
  and the 60-s flow features see the future.
- Compared every detector (25 in total; 24 at 1 s, where NUNC was too slow) under identical rules:
  - a day-wise 80:20 split (train on 4 days, test on the 5th, for all 5 days), plus a forward-in-time
    check;
  - thresholds set on training days only;
  - comparison at an equal measured false-alarm rate;
  - confidence intervals and paired tests;
  - detection delay.

**Where we stand.**
- **Probability of detection:** at 1 false alarm per hour, the best ML detector (LSTM-Shewhart,
  about 16 of 20 attacks) and the best classical detector (Shiryaev–Roberts on an adaptive
  baseline, about 16 of 20) are statistically tied.
- **What the LSTM adds:** it reaches that level without a hand-designed baseline. Its thresholds
  also carry over to future days much better (16.1 vs 12.1 in the forward check).
- **Speed:**
  - LSTM-CUSUM on 60-s bins catches 16 of 20 attacks, 15 of them within 5 minutes. The best
    classical detectors catch about as many, with a median delay of about 2–6 minutes.
  - Paired tests show the speed comes mainly from the **GLR test**. GLR is significantly faster
    than CUSUM in 3 of the 6 runs.
  - On static inputs, putting a forecaster in front also makes detection significantly faster.
  - LSTM-CUSUM vs CUSUM on adaptive inputs: the LSTM is faster on most attacks, but the difference
    is not significant.
- **Open items:**
  - the synthetic sanity check of the LSTM (H1);
  - a BOCPD parameter sweep;
  - the final report and PPT.
- **Unsolved by any method:** low-volume web attacks (SQL injection, XSS), because traffic-volume
  features cannot see them.

---

## Our approach, step by step

This section explains *why* the work is set up the way it is. Each step answers a question the
previous one raised.

### Step 1: Frame intrusion detection as quickest change detection

- Network traffic is a stream. An attack is a moment when that stream stops behaving like normal
  traffic. So the task is **change-point detection**: model the normal ("pre-change")
  distribution f₀, and raise an alarm as soon as the data stop fitting it.
- Classical detection theory says what "best" means (Lorden, Pollak):
  - **shortest detection delay**, subject to
  - **a fixed false-alarm rate.**
- This framing has two consequences for everything below:
  1. A detector must never be trained on attack labels; it only learns what normal looks like.
     This is why the supervised random forest was dropped.
  2. Detectors are only compared at the **same false-alarm rate**, and both speed (delay) and
     probability of detection are reported.

### Step 2: Build data a real-time sensor could actually have

- The dataset's flow CSVs book each flow's *whole* totals at its start time, so a minute's numbers
  include packets that arrive later. A real sensor could never see that.
- We therefore went back to the **raw packet captures** of all five days and counted, per time bin:
  - packets, bytes, TCP and UDP packets;
  - TCP flags (SYN, SYN-ACK, FIN, RST);
  - unique source IPs, destination IPs and destination ports.
- Each bin uses only packets that have already arrived, so the features are **causal**.
- We did this at three time scales (1 s, 10 s, 60 s) to see how the bin size affects detection.
- The labelled flows are used for one thing only: to find *when* each attack happened. That gives
  the 27 attack episodes; the 20 with at least 10 attack flows are scored.

### Step 3: Separate "modelling normal traffic" from "making the decision"

Every detector is built from two parts:

| part | options we compared |
|---|---|
| **A model of normal traffic, f₀**: what turns raw counts into a "surprise" signal | (a) **fixed statistics** ("static" inputs); (b) a hand-designed **adaptive baseline** (rolling median and spread, lagged so an attack can't hide in its own baseline); (c) a linear **AR forecaster** (classical); (d) a non-linear **LSTM forecaster** (ML) |
| **A sequential test**: what turns the surprise signal into an alarm | Shewhart, CUSUM, Shiryaev–Roberts, GLR-CUSUM, multivariate GLR, EWMA, non-parametric tests (NP-CUSUM, Binary-CUSUM, Kernel-CUSUM, NEWMA, NUNC), Bayesian BOCPD |

How the forecasters fit in:
- Both forecasters (AR and LSTM) predict each bin from the bins before it.
- The **standardised forecast error** (innovation) is then fed to the *same* tests as the classical
  detectors.
- If the forecaster is right about normal traffic, these innovations are white noise. Daily rhythm
  and autocorrelation are "explained away", which is exactly what the classical tests assume.

**This is how the ML detector uses classical detection theory:**
- ML estimates f₀, the model of normal traffic.
- Detection theory makes the decision.

It also makes the comparison clean:
- LSTM vs AR isolates the value of a *non-linear* model of normal traffic.
- LSTM-CUSUM vs CUSUM isolates the value of *any* learned model.
- The same LSTM under different tests isolates the value of the test.

### Step 4: Look for leakage before trusting any number

Two leaks were found and removed before the final runs (details in §3):
1. **A naive random 80:20 split of time bins leaks.** Neighbouring bins are nearly identical and
   the LSTM reads overlapping windows, so the test set was mostly training data in disguise. Its
   error looked 2.7× better than it really is.
2. **The flow-CSV features see the future** (Step 2). They were replaced with packet-based bins.

Also checked:
- no feature is derived from labels;
- all normalisation is fitted on training data;
- every training window that touches an attack is masked out.

### Step 5: Design the evaluation so the comparison is fair

- **Split by whole days.** Train on 4 days, test on the 5th, for all 5 days: an 80:20 split
  that keeps long attacks and correlated bins on one side.
- **Cross-check forward in time.** Train only on earlier days. This is the deployment situation.
- **Thresholds come from training days only.**
  - A 20% chunk of each training day is held out, with a 10-minute embargo on both sides.
  - Thresholds are set there for 10 false-alarm targets, from 0.1 to 5 per hour.
- **Compare at equal measured false alarms.** Thresholds never transfer perfectly to a new day, so
  each detector is placed on its own curve and read at a measured 0.5, 1 and 2 false alarms per
  benign hour. A detector that can't get that quiet is marked "not reachable" instead of being
  given an optimistic number.
- **Quantify uncertainty** with only 20 attacks:
  - bootstrap confidence intervals;
  - exact McNemar tests on paired detections;
  - Wilcoxon tests on paired delays;
  - a Holm correction for multiple tests;
  - 5 random seeds for the LSTM (2 at 1 s).
- **Pre-register hypotheses (H1–H5)** in the plan before the runs, then accept or reject them
  (§8).

### Step 6: Choose the LSTM without peeking at test data

- The LSTM's context length and size are chosen from a small grid by validation likelihood on
  training days only.
- All candidates are validated on identical targets.
- One model is trained per fold and seed.

### Step 7: Correct the analysis as problems appeared

The record of fixes made during the work, kept so that the final numbers can be trusted:

| problem | fix |
|---|---|
| BOCPD saturated at the start of each stream, and its statistic capped out on real data | seeded long benign run; the statistic is computed in log space |
| LSTM grid candidates were validated on different targets | common validation mask |
| The first protocol compared methods at train-calibrated thresholds whose realised false-alarm rates differed | 10 calibration targets plus reading every method at equal *measured* FA/h |
| Measured trade-off curves zig-zagged | non-decreasing (isotonic) fit |
| Unreachable FA/h levels were being extrapolated | marked n/r |
| Paired tests compared methods at different realised FA/h | each method at its loosest threshold with FA/h ≤ 1 |
| A claim that the LSTM "mainly buys speed" | withdrawn after paired delay tests showed it was not significant |

### Step 8: Report probability of detection *and* speed

Detection delay is reported at matched false alarms as:
- the median delay;
- the number of attacks caught within 1, 5 and 15 minutes, out of all 20, so that a detector can't
  look fast by catching only easy attacks;
- paired delay tests (§7).

All runs were done on a 14-core laptop, restricted to its 12 fast cores (0–11). Total compute was
about 9 hours.

---

## 1. Bottom line

1. **The best ML detector matches the best classical detector. It does not beat it.** At 10 s bins
   with a day-wise split, at a *measured* rate of 1 false alarm per benign hour:

   | | best ML | best classical |
   |---|---|---|
   | detector | **LSTM-Shewhart** (static inputs) | **Shiryaev–Roberts** (adaptive-baseline inputs) |
   | attacks detected (of 20) | **15.9** (95% CI 12–19) | **16.3** (CI 13–19) |

   The confidence intervals overlap almost completely. With 20 episodes, a gap of about one
   detection can't be resolved.
2. **What the LSTM buys is not having to hand-design a baseline.** It is trained only on benign
   traffic and sees raw ("static") features.
   - **With raw (static) inputs:** the LSTM clearly improves on the classical tests. LSTM-CUSUM gets
     12.0 vs 6.1 for CUSUM, and LSTM-Shewhart 15.9 vs 14.0 for Shewhart.
   - **With the hand-built adaptive baseline:** the classical tests are already as good, and adding
     the LSTM gives nothing (LSTM-CUSUM 11.5 vs CUSUM 15.0).
3. **In the forward-in-time cross-check, the LSTM is the clear winner (train on the past, test on the next day).**
   - **Static inputs:** LSTM-Shewhart gets 16.1 vs 12.1 for the best classical detector, AR-CUSUM.
   - **Adaptive inputs:** the classical detectors' thresholds can't be calibrated forward. With only
     1.6–5.6 h of earlier benign data, almost none of them get down to 1 FA/h on the next day (§6).
4. **Time scale matters more than the method:**
   - 10 s and 60 s bins are best (about 15–17 of 20).
   - 1 s bins are worst (at most 12 of 20) for every family of methods.
5. **Some attacks are never seen by any volume-based method:** Web SQL injection (21 flows) and the
   two small PortScans on static inputs. Some "stealthy" attacks are caught only through side
   effects: Heartbleed through its bulk transfer, Infiltration through the port scan that follows it.
6. **Leakage:** a naive random 80:20 split of time bins leaks badly (§3). All results use a
   **day-wise** 80:20 split: train on 4 days, test on the 5th, repeated for all 5 days.

---

## 2. Data and protocol

| item | value |
|---|---|
| traffic | 5 days of raw PCAP → causal per-bin packet features (1 s, 10 s, 60 s bins) |
| episodes | 27 labelled attack episodes (14 attack types), built from the flow labels. **20 "main" episodes (≥ 10 attack flows) are scored.** The other 7 are 1–7-flow fragments next to the real attack phases; they are excluded from scoring *and* from the false-alarm count |
| split (main) | **leave-one-day-out**: train on 4 days, test on the 5th (5 folds) |
| split (cross-check) | **forward**: test on day k, train on days < k only (4 folds) |
| what "training" uses | benign bins only. Attack bins plus a grace margin are masked; labels are used only to find benign time |
| calibration | 20% of each training day (a contiguous chunk whose position rotates by day), with a 10-min embargo on both sides. Thresholds are set there for 10 FA/h targets (0.1 … 5) |
| headline metric | episodes detected at a **measured** FA/h of 0.5 / 1 / 2 / 5 on the test day. Read off each method's train-calibrated curve with a non-decreasing (isotonic) fit in log FA/h |
| uncertainty | 95% bootstrap CI over episodes (2000 resamples); LSTM: mean ± sd over 5 seeds (2 seeds at 1 s) |
| paired tests | exact McNemar per episode, each method at its loosest train-cal threshold with measured FA/h ≤ 1 |
| automatic checks | the split asserts (no train/test overlap, embargo kept) and the causality checks (output at time t is unchanged when data after t changes) **passed for every detector in all 7 runs** |

Input variants:
- **static**: features standardised with fixed training statistics.
- **adaptive**: features minus a slowly updated running baseline (the classical hand-designed
  "remove the daily trend" step).

---

## 3. Leakage check and what was changed

| check | result | action |
|---|---|---|
| label columns among the features | none, at any scale | — |
| **naive random 80:20 split over individual 10-s bins** | 99.9% of test windows contain training targets. Test NLL 0.057 vs 0.152 under the day-wise split, so it looks about **2.7× better than it really is** | **not used.** The day-wise split is used instead |
| look-ahead in the 60-s **flow** features (from the CIC CSV files) | whole-flow totals are booked at the flow's *start* time. On Wednesday, 71% of packets belong to flows longer than 60 s, so a bin "knows" traffic that hasn't happened yet | **replaced** by causal 60-s bins built from packet timestamps (`data/bins_pcap_60s.parquet`) |
| normalisation statistics | computed on the training days of each fold only | — |
| attack-adjacent data in training | attack bins plus grace, *and* every input window that touches them, are masked out of LSTM training | — |

The leaky naive split was run only to *measure* the leak (`results/cv/leakage_check.json`). None of the results
below use it.

---

## 4. The ML model, explained

**Idea: the ML learns what normal looks like; classical detection theory makes the decision.**

1. **Forecaster (ML).** A 1-layer LSTM reads the last L bins of the feature vector and predicts the
   next bin as a Gaussian: a mean μ̂ₜ and a standard deviation σ̂ₜ per feature.
   - It is trained by Gaussian negative log-likelihood on **benign data only** (Adam, early stopping,
     the last 15% of each day used for validation).
   - It never sees an attack label as a target. It is a model of normal traffic.
2. **Innovations.** rₜ = (xₜ − μ̂ₜ) / σ̂ₜ.
   - If the model of normal traffic is right, rₜ is approximately white N(0, 1). Normal daily
     rhythm, autocorrelation and the variance changing with load are all "explained away".
   - An attack makes rₜ large and keeps it large.
3. **Classical sequential test on rₜ.** CUSUM, Shiryaev–Roberts, GLR-CUSUM or Shewhart, with
   thresholds calibrated on training days for a target false-alarm rate. These are the same tests as
   the classical contestants. The only change is the input: learned innovations instead of raw or
   AR-whitened features.
4. **Model selection (no test data used).**
   - A small grid over context L × hidden size, chosen by validation NLL on training data, with all
     candidates validated on identical targets.
   - **10 s:** L ∈ {30, 60}, hidden ∈ {32, 64}.
   - **60 s:** L ∈ {15, 30}, hidden 32.
   - **1 s:** L ∈ {60, 120}, hidden 32.
   - One model per fold × seed, so 25 models per run at 10 s and 60 s, and 10 at 1 s.
   - What was selected at 10 s static: (L 30, h 64) in 15 cases, (60, 64) in 10.

The classical **AR-whitened** detectors do exactly the same thing with a linear forecaster: a
per-channel AR(p) model with the order chosen by BIC. **AR vs LSTM is therefore the clean test of
whether a non-linear learned model of normal traffic helps.**

The autoencoder (AE, AE + CUSUM) is the older ML baseline, kept for reference. The supervised
random forest was removed by decision: it needs attack labels, so it doesn't solve the same
problem.

---

## 5. Main results — day-wise split, 10 s bins

Episodes detected (of 20) at equal measured false-alarm rate. **n/r** = the method's strictest
train-calibrated threshold still gave a higher FA/h, so no honest value exists. **≥** = beyond the
method's loosest measured point (a lower bound).

### 5a. Static inputs (`results/cv/summary_pcap10_static_lodo.md`)

| method | family | @0.5 FA/h | **@1 FA/h** | 95% CI | @2 FA/h | µs/sample |
|---|---|---|---|---|---|---|
| **LSTM-Shewhart** | ML | 13.6 ± 0.4 | **15.9 ± 0.1** | 12–19 | ≥16.9 | 30 |
| LSTM-GLR-CUSUM | ML | 12.6 ± 1.1 | 14.0 ± 0.7 | 9–18 | 14.9 | 36 |
| Shewhart | classical IID | 11.4 | ≥14.0 | 10–18 | ≥14.0 | 0.1 |
| AR-Shewhart | classical AR | 7.3 | 13.2 | 9–17 | 15.0 | 0.5 |
| AR-GLR-CUSUM | classical AR | 10.8 | 12.7 | 9–17 | 13.0 | 4.1 |
| LSTM-Shiryaev-Roberts | ML | n/r | 12.1 ± 0.6 | 8–16 | 13.1 | 32 |
| AE (unsup.) | ML (old) | 12.0 | 12.0 | 8–16 | 14.0 | 0.7 |
| LSTM-CUSUM | ML | n/r | 12.0 ± 0.3 | 8–16 | 12.7 | 29 |
| AR-CUSUM | classical AR | 9.0 | 9.0 | 5–13 | 11.0 | 0.5 |
| CUSUM | classical IID | 2.6 | 6.1 | 2–10 | 11.2 | 0.2 |
| Shiryaev-Roberts | classical IID | 2.5 | 6.1 | 2–10 | 11.9 | 0.3 |
| BOCPD | classical Bayesian | 1.9 | 4.5 | 2–8 | 10.0 | 105 |

Paired tests at matched FA/h ≤ 1:

| A | B | A only | B only | p |
|---|---|---|---|---|
| LSTM-CUSUM | CUSUM | 7 | 1 | 0.07 |
| LSTM-SR | SR | 7 | 1 | 0.07 |
| LSTM-CUSUM | AR-CUSUM | 4 | 1 | 0.38 |

The direction is consistent (the LSTM helps static CUSUM-type tests), but it is not significant
with 20 episodes.

![Train-calibrated trade-off, 10 s static inputs](results/cv/pcap10_static_lodo/tradeoff_traincal.png)

*Figure 1. 10-s bins, static inputs. Each point is one false-alarm target calibrated on training
days, placed at the false-alarm rate it actually produced on the test days. Up and to the left is
better. LSTM-Shewhart (green) dominates at low false-alarm rates.*

### 5b. Adaptive-baseline inputs (`results/cv/summary_pcap10_adaptive_lodo.md`)

| method | family | @0.5 | **@1** | 95% CI | @2 |
|---|---|---|---|---|---|
| **Shiryaev-Roberts** | classical IID | 13.4 | **16.3** | 13–19 | 17.3 |
| CUSUM | classical IID | 12.0 | 15.0 | 11–18 | 17.0 |
| GLR-CUSUM | classical IID | 7.0 | 14.0 | 10–17 | 15.6 |
| Binary-CUSUM | classical non-par. | n/r | 13.5 | 10–17 | 15.8 |
| LSTM-GLR-CUSUM | ML | 11.3 | 12.7 ± 0.8 | 8–16 | 14.7 |
| LSTM-Shiryaev-Roberts | ML | n/r | 11.8 ± 0.9 | 8–16 | 14.7 |
| LSTM-CUSUM | ML | n/r | 11.5 ± 0.9 | 8–16 | 14.9 |
| AR-CUSUM | classical AR | 8.2 | 9.0 | 5–13 | 11.0 |

Paired tests:
- **Shiryaev–Roberts beats LSTM-Shiryaev–Roberts:** 8 vs 0 episodes, p = 0.008. This is still
  significant after a Holm correction over the 5 tests in this run.
- **CUSUM beats AR-CUSUM:** 7 vs 0, p = 0.016. This does not survive Holm.

**With an adaptive baseline, putting a forecaster (AR or LSTM) in front of the test hurts.** The
baseline has already removed the slow structure. The forecaster then also learns to "predict away"
part of a sustained attack, because its input window fills with attack traffic.

![Train-calibrated trade-off, 10 s adaptive inputs](results/cv/pcap10_adaptive_lodo/tradeoff_traincal.png)

*Figure 2. 10-s bins, adaptive-baseline inputs. Here the plain classical tests (Shiryaev–Roberts,
CUSUM) are at least as good as their LSTM versions.*

---

## 6. Robustness

### 6a. Other time scales (day-wise split, det @ 1 FA/h)

| scale / variant | best ML | best classical | comment |
|---|---|---|---|
| 60 s static | LSTM-Shewhart **15.0** (CI 11–18) | AR-Shewhart **15.0** (CI 11–18) | tie; AR models remove most of the structure at 60 s |
| 60 s adaptive | LSTM-CUSUM 16.2 ± 0.6 | CUSUM **16.8** (CI 13–19) | tie; LSTM vs CUSUM p = 1.0 |
| 1 s static | LSTM-CUSUM / LSTM-SR 10.3 | AR-MV-GLR 10.2 | AE + CUSUM (old ML) is best at ≥12.0. LSTM-SR beats IID SR, 11 vs 0, p = 0.001 (survives Holm); 1 s is noisy for everyone |

### 6b. Forward-in-time split, 10 s (train on past days only)

| variant | best ML @1 | best classical @1 | paired test |
|---|---|---|---|
| static | **LSTM-Shewhart 16.1 ± 0.5** (CI 12–19); LSTM-CUSUM 14.7 | AR-CUSUM 12.1; CUSUM 10.4 | LSTM-CUSUM vs CUSUM 5 vs 0, p = 0.06 |
| adaptive | n/r | n/r — 23 of 25 methods can't reach 1 FA/h | — |

**Why the forward adaptive run can't be calibrated (not a bug).**
- The Tuesday fold is calibrated on **1.6 h of Monday only**.
- Monday's adaptive residuals are much quieter than other days', so the thresholds are far too
  low. CUSUM's 1-FA/h threshold is **6.6** there, vs **43.9** for the same Tuesday under
  leave-one-day-out.
- Static inputs don't have this problem: their thresholds are similar across folds.

Only the oracle threshold (best single threshold on the test days, for reference only) gives
numbers for this run: CUSUM 17, Shiryaev–Roberts 15, LSTM-SR 13.4, LSTM-CUSUM 13.2.

**Practical reading:** if only a little history is available, the LSTM on static inputs is the
safer deployment. Its thresholds transfer to a new day. The adaptive classical detectors' thresholds
don't.

### 6c. Per attack group (10 s, static, day-wise, matched FA/h ≤ 1)

| method | flood (4) | scan (5) | brute force (3) | slow DoS (2) | stealthy (6) | total |
|---|---|---|---|---|---|---|
| LSTM-Shewhart | 4 | 3 | 3 | 2 | 4 | 16 |
| Shewhart | 3 | **5** | 1 | 2 | 3 | 14 |
| AR-Shewhart | 3 | 3 | 1 | 2 | 4 | 13 |
| LSTM-CUSUM | 4 | 3 | 1 | 2 | 2 | 12 |
| AR-GLR-CUSUM | 2 | 3 | 3 | 2 | 2 | 12 |

No single method wins every group: IID Shewhart is the only one that catches all 5 scans.
Within the "stealthy" group:

| attack | caught? | how |
|---|---|---|
| Infiltration (both parts) | by almost everything | through its follow-on internal port scan |
| Heartbleed | — | through its bulk data transfer |
| Bot | inconsistently | — |
| Web-XSS | rarely | detection delay > 20 min, likely coincidental |
| **Web SQL injection** | **never** | — |

---

## 7. Detection delay — who detects earliest, with high probability

The project asks for the detector that detects attacks **early** and with a **high probability of
detection**. Those two goals trade off against the false-alarm rate: any detector gets faster with
a lower threshold. So every detector is compared at **matched false alarms**: its loosest
train-calibrated threshold whose measured rate on the test days is ≤ 1 per hour.

How delay is measured:
- **Delay** = time from the labelled start of the attack to the first alarm.
- It is reported for detected attacks, together with how many of **all 20** attacks are caught
  within 1, 5 and 15 minutes.
- The "within deadline" counts are the fair ranking numbers. A missed attack counts as never caught,
  so a detector can't look fast by catching only the easy attacks.

### 7a. 10-s bins, day-wise split

| detector | inputs | FA/h | detected (of 20) | median delay | ≤ 1 min | ≤ 5 min | ≤ 15 min |
|---|---|---|---|---|---|---|---|
| **LSTM-GLR-CUSUM** | adaptive | 0.93 | 12 | **65 s** | 6 | **11** | 12 |
| **LSTM-GLR-CUSUM** | static | 0.67 | 13 | 80 s | 4 | 10 | 13 |
| Shewhart | static | 0.73 | 14 | 65 s | **7** | 10 | 12 |
| **LSTM-Shewhart** | static | 0.87 | 16 | 210 s | 6 | 9 | 15 |
| GLR-CUSUM | adaptive | 0.80 | 12 | 145 s | 2 | 9 | 12 |
| Shiryaev–Roberts | adaptive | 0.73 | **17** | 320 s | 2 | 8 | **16** |
| LSTM-CUSUM | static | 0.89 | 12 | 135 s | 0 | 8 | 12 |
| AR-CUSUM | static | 0.98 | 9 | 100 s | 1 | 7 | 8 |
| CUSUM | adaptive | 0.77 | 15 | 370 s | 1 | 6 | 15 |
| CUSUM | static | 0.98 | 6 | 570 s | 0 | 1 | 4 |
| BOCPD | static | 0.59 | 2 | 65 s | 1 | 2 | 2 |

### 7b. 60-s bins, adaptive inputs (the fastest setting overall)

| detector | FA/h | detected | median delay | ≤ 1 min | ≤ 5 min | ≤ 15 min |
|---|---|---|---|---|---|---|
| **LSTM-CUSUM** | 0.93 | 16 | **60 s** | **11** | **15** | 16 |
| LSTM-Shiryaev–Roberts | 0.89 | 15 | 60 s | 10 | 13 | 15 |
| LSTM-GLR-CUSUM | 0.67 | 15 | 60 s | 9 | 14 | 14 |
| CUSUM | 0.77 | **17** | 120 s | 5 | 14 | **17** |
| Shiryaev–Roberts | 0.70 | 16 | 150 s | 6 | 14 | 16 |
| GLR-CUSUM | 0.73 | 14 | 120 s | 6 | 12 | 14 |
| AR-CUSUM | 0.66 | 14 | 120 s | 6 | 12 | 13 |

### 7c. 1-s bins, static

At 1-s bins everything is slower and catches less.

| detector | detected | median delay | ≤ 5 min |
|---|---|---|---|
| AE + CUSUM (old ML baseline) | 12 | 122 s | 10 |
| Shewhart | 8 | 58 s | 8 |
| LSTM-CUSUM | 12 | 256 s | 6 |
| CUSUM | 6 | 702 s | 1 |

### Reading the delay results

- **Highest probability of detection is slower.** Shiryaev–Roberts and CUSUM on adaptive inputs
  catch the most attacks (15–17), but their median delay is 5–6 min at 10-s bins. They accumulate
  small evidence slowly.
- **The fastest detectors are the GLR-type tests and the LSTM-based tests.** LSTM-GLR-CUSUM catches
  half of what it detects within about a minute. GLR estimates the size of the change instead of
  assuming one, so it reacts quickly to large changes.
- **Best combined (early *and* high probability): LSTM-CUSUM on 60-s adaptive bins.**
  - 16 of 20 detected; 11 within 1 min; 15 within 5 min.
  - Classical CUSUM on the same inputs: 17 detected, but only 5 within 1 min and 14 within 5 min.
  - LSTM-CUSUM is faster on 11 of the 16 attacks both detect, slower on 4. That is consistent,
    but not significant (p = 0.12; see §7d).
- **Static IID CUSUM and Shiryaev–Roberts are both slow and weak** (median about 9–10 min, 6
  detected). They need the adaptive baseline or a forecaster in front.

Delay caveats:
- **Resolution is one bin.** At 60-s bins, "60 s" means "in the first bin", so 10-s and 60-s
  delays aren't equally precise.
- **Means are inflated by a few very late alarms** (up to about 2 h). Most of these are in the
  3-hour Bot episode, or are probably coincidental, so the tables use medians and deadline counts.
### 7d. Paired delay tests (`results/cv/delay_tests.md`, script `src/delay_analysis.py`)

How the tests work:
- **Method:** Wilcoxon signed-rank test on the delays of the attacks **both** detectors catch, with
  each detector at matched FA/h ≤ 1. Tied delays (common at 60-s bins) are dropped.
- **Correction:** Holm correction over the 8 pairs in each run.
- **Columns:** "A faster / B faster" = number of commonly detected attacks where A, or B, raised
  the alarm first.

| run | A vs B | both detected | A faster / B faster / tie | median delay A vs B | p | p (Holm) |
|---|---|---|---|---|---|---|
| 10 s static | **LSTM-GLR vs LSTM-CUSUM** | 11 | 11 / 0 / 0 | 80 s vs 130 s | 0.001 | **0.008** |
| 10 s adaptive | **LSTM-GLR vs LSTM-CUSUM** | 10 | 10 / 0 / 0 | 65 s vs 160 s | 0.002 | **0.014** |
| 10 s adaptive | **GLR-CUSUM vs CUSUM** | 12 | 10 / 1 / 1 | 145 s vs 295 s | 0.003 | **0.017** |
| 60 s static | **LSTM-GLR vs GLR-CUSUM** | 11 | 11 / 0 / 0 | 60 s vs 120 s | 0.001 | **0.008** |
| 60 s static | **AR-CUSUM vs CUSUM** | 9 | 9 / 0 / 0 | 120 s vs 360 s | 0.004 | **0.027** |
| 60 s static | **LSTM-GLR vs LSTM-CUSUM** | 11 | 9 / 0 / 2 | 60 s vs 120 s | 0.004 | **0.027** |
| 60 s static | **GLR-CUSUM vs CUSUM** | 9 | 8 / 0 / 1 | 120 s vs 360 s | 0.008 | **0.039** |
| 60 s static | LSTM-CUSUM vs CUSUM | 7 | 7 / 0 / 0 | 180 s vs 360 s | 0.016 | 0.062 |
| 60 s adaptive | LSTM-CUSUM vs CUSUM | 16 | 11 / 4 / 1 | 60 s vs 120 s | 0.115 | 0.81 |
| 60 s adaptive | LSTM-CUSUM vs AR-CUSUM | 14 | 9 / 2 / 3 | 60 s vs 120 s | 0.022 | 0.18 |
| 10 s static | LSTM-CUSUM vs CUSUM | 5 | 5 / 0 / 0 | 140 s vs 580 s | 0.063 | 0.44 |
| 10 s adaptive | LSTM-GLR vs GLR-CUSUM | 10 | 9 / 1 / 0 | 65 s vs 135 s | 0.045 | 0.22 |
| 10 s forward, static | LSTM-GLR vs LSTM-CUSUM | 14 | 11 / 1 / 2 | 85 s vs 175 s | 0.028 | 0.22 |
| 1 s static | all 8 pairs | ≤ 9 | — | — | ≥ 0.25 | 1.0 |

What the tests show:
1. **The test statistic matters most for speed.** GLR, which estimates the size of the change,
   alarms earlier than CUSUM, which assumes a fixed size. This holds with and without the LSTM,
   and is significant in 3 of the 6 runs. In every run GLR is faster on most commonly detected
   attacks.
2. **On static inputs, a forecaster in front (AR or LSTM) makes detection faster.** It is
   significant at 60 s: AR-CUSUM vs CUSUM, and LSTM-GLR vs GLR-CUSUM.
3. **On adaptive inputs the LSTM's speed advantage over the classical test is not significant.**
   It is faster on most attacks, but with 10–16 commonly detected attacks the tests can't confirm
   it.
4. **At 1-s bins there is not enough overlap** (≤ 9 commonly detected attacks) for any conclusion.

**Overall, for early and reliable detection:**
- **LSTM-GLR-CUSUM is the fastest.** Median about 60–80 s; significantly faster than LSTM-CUSUM.
- **LSTM-CUSUM (60-s, adaptive) is the best balance.** It catches more attacks (16 of 20) and is
  almost as fast: 15 within 5 min.

---

## 8. Hypotheses from the plan (§6.6)

| | hypothesis | verdict |
|---|---|---|
| H1 | synthetic: no ML gain on IID data, gain on non-linear data | **not tested.** The synthetic LSTM experiment was not run in this phase |
| H2 | 10 s: LSTM-CUSUM ≥ AR-CUSUM ≥ CUSUM | **holds for static inputs** (12.0 ≥ 9.0 ≥ 6.1; forward 14.7 ≥ 12.1 ≥ 10.4), but not significant. **Rejected for adaptive inputs** (CUSUM 15.0 > LSTM 11.5 > AR 9.0) |
| H3 | LSTM + sequential test > LSTM + plain threshold (Shewhart) | **mixed.** Rejected for static inputs: Shewhart is better (15.9 vs 12.0 at 10 s; 15.0 vs 11.4 at 60 s), because accumulating tests also accumulate slow benign day-to-day level differences. Holds for adaptive inputs and at 1 s (e.g. 16.2 vs 14.5 at 60 s adaptive) |
| H4 | forecast-residual methods hit their FA target more accurately | **not supported in general.** Median realised FA/h at a 1/h target, 10 s static: AR 1.12, LSTM 1.83, IID 2.03. 10 s adaptive: LSTM 2.6, IID 2.38, AR 3.15. Thresholds overshoot on new days for every family |
| H5 | no method wins every attack group; stealthy attacks stay undetected | **first part holds.** The second part partly holds: SQL injection and XSS are essentially undetected. Infiltration and Heartbleed are caught only through volume side effects |

---

## 9. Cost

| | µs per sample | context |
|---|---|---|
| IID CUSUM / SR / Shewhart | 0.1–0.3 | — |
| AR-whitened | 0.5–4 | — |
| LSTM detectors | 15–45 | about 100× IID CUSUM, but still only 10–20 ms of CPU per hour of traffic at 10 s bins (360 bins/h): negligible |
| BOCPD and NUNC | about 100 (about 270 at 1 s) | the slowest, and no accuracy benefit here |

Wall-clock time for the CV runs (cores 0–11 only):

| run | time |
|---|---|
| 10 s day-wise | about 86 min each |
| 60 s | about 26 min each |
| 1 s | 121 min classical + 55 min LSTM |

---

## 10. Caveats (read before quoting numbers)

1. **Only 20 episodes.** CIs are ±3–4 detections. Most method differences are within noise; only the
   p-values marked as surviving Holm should be called significant.
2. **Measured vs target FA/h.**
   - Thresholds calibrated on training days usually overshoot on the test day, by 1.5–3× (day-wise)
     and much more for adaptive-forward.
   - The headline therefore compares at the *measured* FA/h. That uses the test day's false-alarm
     count to place each method on its own curve, but never to choose a threshold.
3. **Oracle column** (in the per-run summaries): the best single threshold on pooled test days. It is
   a reference only, not an upper bound on the per-fold thresholds.
4. **Reduced settings at 1 s:**
   - the LSTM was run with 2 seeds, not 5;
   - the oracle grid has 20 points;
   - NUNC was skipped (about 1.6 ms per sample).
5. **CUSUM-Poisson on adaptive inputs isn't meaningful:** the inputs are no longer counts. Its
   rows are kept only for completeness.
6. **AE rows** use the same split and calibration but no seed repeats.
7. Detections of Web-XSS and Bot with very long or zero delays may be coincidental overlaps with
   other traffic.

---

## 11. Recommendation for the report

- **Headline:** "A benign-trained LSTM forecaster combined with a classical sequential test matches
  the best hand-designed classical detector (about 16 of 20 attacks at 1 false alarm per hour). It
  does so without a hand-built adaptive baseline, and its thresholds transfer to unseen future days
  better."
- **For early detection, recommend LSTM-CUSUM on 60-s bins.** It catches 16 of 20 attacks, 15
  within 5 min, at < 1 false alarm per hour (§7).
- **If speed matters most, use LSTM-GLR-CUSUM.** Its median delay is about 1 min, and it is
  significantly faster than CUSUM-type tests, at the cost of a few fewer detections (§7d).
- Report LSTM-Shewhart and LSTM-CUSUM, with Shiryaev–Roberts / CUSUM on adaptive inputs as the
  classical reference. Show §5a, §5b, §6b and the trade-off figures
  (`results/cv/<run>/tradeoff_traincal.png`).
- **State clearly:** no ML or classical detector catches low-volume application-layer attacks (SQLi,
  XSS) from traffic-volume features. That needs payload or flow-content features, which are outside
  the scope of change-point detection on counts.
