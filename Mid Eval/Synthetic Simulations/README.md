# Online Change-Point Detection for Network Surveillance
### Preliminary research study — mathematical models, controlled simulations and statistical inference



**Research question.** How do false-alarm constraints, an unknown attack/change magnitude, distributional modelling, and the GLR memory window affect the speed of online change detection?

> **Central inference.** In these controlled experiments, CUSUM detects persistent distribution changes by accumulating likelihood evidence; its false-alarm frequency and detection delay are linked. A CUSUM designed for the **wrong** changed distribution can be substantially slower, while a windowed GLR detector often recovers much of that loss. Moving from Gaussian observations to Poisson event counts changes the **likelihood model**, not the fundamental sequential-detection mechanism. Larger GLR windows eventually offer diminishing detection benefit while computation increases.

**Scope restriction:** These are **synthetic distributions**, not recorded DDoS attacks or observations from network devices. Our results demonstrate model-based statistical behaviour, **not validated real-world cyberattack detection**.

---

## 1. Research formulation and metrics

We observe a stream sequentially:

$$
X_t\sim\begin{cases}
f_0,&t<\gamma,\\
f_1,&t\geq\gamma.
\end{cases}
$$

Here **γ** is the *first changed observation* and **T** is the *first threshold-crossing alarm*. An alarm with $T<\gamma$ is a **false alarm**, not a successful early detection. For a successfully detected change, delay is $T-\gamma$ observations; a first-changed-sample alarm has zero delay under this convention.

The known-parameter CUSUM statistic is

$$
\ell_t=\log\frac{f_1(X_t)}{f_0(X_t)},\qquad
W_t=\max\{0,W_{t-1}+\ell_t\},\qquad
T=\inf\{t:W_t\geq b\}.
$$

Under an indefinitely benign stream,

$$
ARL_0=E_\infty[T],\qquad FAR=\frac{1}{ARL_0}.
$$

**ARL** and its reciprocal **FAR** measure sequential first-false-alarm performance; they are *not* classification accuracy or a per-sample false-positive percentage. Average delays are estimated over independent change simulations, with approximately 95% Monte Carlo confidence intervals where applicable. Thresholds are calibrated **separately** when comparing different detectors; their *achieved* null ARLs must also be checked.

---

## 2. Parts 5.1–5.2 — Gaussian CUSUM: moderate versus stronger mean shifts

Initially,

$$
f_0=N(0,1),\quad f_1=N(\delta,1),\quad
\ell_t=\delta X_t-\frac{\delta^2}{2},\quad
D(f_1\Vert f_0)=\frac{\delta^2}{2}.
$$

Both demonstrations use **1,000 observations**, the first changed observation **γ = 501**, and an illustrative **uncalibrated threshold b = 8**.

| Quantity | Example 1 (δ = 0.75) | Example 2 (δ = 1.5) |
|---|---:|---:|
| First change | 501 | 501 |
| First alarm | **539** | **516** |
| Single-path observed delay | **38** | **15** |
| KL divergence per changed observation | 0.28125 | 1.125 |

### Figure 1 — Raw observations, moderate Gaussian mean shift

![Gaussian observations around the change](results/1_gaussian_eg1/01_observations.png)

**Observation.** After sample 501, the mean increases from zero to 0.75; nevertheless, ordinary noise makes the two observed regimes overlap substantially. Several post-change points look similar to benign points. The vertical ground-truth marker is known to the simulator, **not** to the detector.

**Inference.** **A single observation provides weak evidence about a small distribution change.** The detector should aggregate information over consecutive observations rather than trigger on one unusually high Gaussian value.

### Figure 2 — Moderate change: first CUSUM alarm at 539

![CUSUM detection for Gaussian shift 0.75](results/1_gaussian_eg1/02_cusum_with_change.png)

**Observation.** The CUSUM statistic frequently resets before the change and accumulates evidence more persistently afterward. Its first crossing of threshold 8 is at $T=539$, giving 38 simulated observations of delay. The plotted curve continues after the first crossing for visual explanation; actual first-alarm monitoring would stop or reset.

**Inference.** **CUSUM is able to detect a modest persistent change even when the raw data are noisy.** The 38-sample result is **one trajectory**, not a mean delay or a reliability guarantee.

### Figure 3 — Stronger Gaussian change: first alarm at 516

![CUSUM detection for Gaussian shift 1.5](results/2_gaussian_eg2/02_cusum_with_change.png)

**Observation.** With $\delta=1.5$, the statistic rises much more sharply and first alarms at $T=516$, only 15 samples after onset. Doubling $\delta$ increases Gaussian KL information by a factor of four: $1.125/0.28125=4$.

**Inference.** **More statistically separated distributions can generally be detected more quickly.** The two example delays illustrate this mechanism, but cannot independently establish an average-delay comparison. Later Monte Carlo studies provide population-level estimates.

---

## 3. Part 5.3 — False-alarm calibration and detection delay

Classical CUSUM was evaluated under benign $N(0,1)$ observations. For $\delta=0.75$, we used **1,400 independent benign stopping-time trials per threshold** (without replacing unalarmed trials with arbitrary deadlines).

| CUSUM threshold $b$ | Measured $ARL_0$ | $FAR=1/ARL_0$ |
|---:|---:|---:|
| 3 | 148.65 | 0.006727 |
| 4 | 444.75 | 0.002248 |
| 5 | 1,261.22 | 0.000793 |
| 6 | 3,624.37 | 0.000276 |

### Figure 4 — CUSUM threshold versus no-change ARL

![Threshold versus average run length](results/3_monte_carlo_arl/01_threshold_vs_arl.png)

**Observation.** Raising $b$ from 3 to 6 increases the mean time to a first false alarm from roughly 149 to 3,624 observations. The vertical axis is logarithmic; interval bars reflect Monte Carlo uncertainty.

**Inference.** **False-alarm control has a real cost: stricter thresholds make evidence accumulation harder.** This graph establishes why comparing algorithms with the same numerical threshold is unfair; they must instead be compared at similar achieved benign $ARL_0$.

For a separate changed-stream study at $\delta=0.75,b=5$, each candidate change time was evaluated using **3,200 independent trials**. Only runs still monitoring when the change began were included in conditional mean delay.

| First changed observation $\gamma$ | Runs surviving to change | Conditional mean delay |
|---:|---:|---:|
| 1 | 3,200 / 3,200 | 16.33 |
| 26 | 3,164 / 3,200 | 15.07 |
| 76 | 3,032 / 3,200 | 14.37 |
| 151 | 2,856 / 3,200 | 15.05 |

### Figure 5 — Mean detection delay at different change times

![Conditional delay by change time](results/5_gaussian_delay/02_conditional_delay_by_change_time.png)

**Observation.** Estimated delay ranges from about 14.4 to 16.3 observations and is not monotonically related to onset time. The number of runs surviving to change decreases for later change times; e.g., only **89.25%** survive to $\gamma=151$.

**Inference.** **Pre-change observations influence the detector's state at attack onset, and premature alarms must be recorded separately.** These are conditional averages at selected start times—not a proof of Lorden's worst-history WADD or Pollak's exact supremum.

---

## 4. Part 5.4 — Checking the KL-information delay scale

In the classical Gaussian example,

$$
D(N(0.75,1)\Vert N(0,1))=\frac{0.75^2}{2}=0.28125.
$$

The first-order asymptotic quickest-detection prediction for small $FAR$ is

$$
\operatorname{delay}\sim\frac{|\log FAR|}{D(f_1\Vert f_0)},\qquad
\frac{1}{D}=\boxed{3.556}.
$$

### Figure 6 — Empirical delay versus −log(FAR)

![Observed detection delay versus KL asymptotic prediction](results/4_kl_delay_verification/01_empirical_vs_kl_delay.png)

**Observation.** The fitted Monte Carlo slope over the examined thresholds is **3.508**, close to theoretical slope **3.556**, yet the simulated points sit noticeably below the uncorrected asymptotic line. Measured delay divided by $\log(ARL_0)/D$ is approximately 0.525, 0.573, 0.659, and 0.690 across thresholds 3–6.

**Inference.** **The simulation supports the predicted information-versus-delay trend, not exact finite-threshold equality.** The classical formula is a *first-order asymptotic relationship*; a close fitted slope from four thresholds does not independently prove the minimax limit.

---

## 5. Part 5.5 — Does unknown Gaussian attack magnitude matter?

We compare three detectors for $N(0,1)\rightarrow N(\delta_a,1)$:

1. **Oracle CUSUM:** Designed using the actual $\delta_a$ (nondeployable benchmark).
2. **Mismatched CUSUM:** Always assumes $\delta_d=1.25$.
3. **Windowed Gaussian GLR:** Estimates positive post-change mean from recent segments with a window of **80** samples.

The one-sided GLR score for a segment with length $m$ and sum $S$ is

$$
G_{k:t}=\frac{[\max(0,S)]^2}{2m};\qquad G_t=\max_k G_{k:t}.
$$

Each detector is calibrated toward $ARL_0\approx250$ with separate benign simulations. Achieved ARL is verified using **650 fresh benign trials**, and delay uses **900 changed trials** per setting.

| Actual shift | Oracle mean delay | Wrong-design CUSUM | Windowed GLR |
|---:|---:|---:|---:|
| 0.40 | 25.35 | **37.81** | **32.60** |
| 0.75 | 10.95 | 12.37 | 12.27 |
| 1.25 | 4.53 | 4.47 | 4.75 |

### Figure 7 — Check achieved false-alarm rates first

![Gaussian GLR versus CUSUM achieved ARL](results/6_gaussian_glr_comparison/01_actual_arl_matching.png)

**Observation.** Measured ARLs are near, but not exactly equal to, the target of 250. At the weakest shift, the oracle's independently measured ARL is **216**, compared with approximately **256** for the mismatched detector and **255** for GLR.

**Inference.** **Interpret the speed rankings as *approximately* false-alarm-matched evidence, not a definitive minimax comparison.** The oracle's smaller ARL in that configuration allows more frequent benign alarms, which may make its measured delay somewhat more favorable.

### Figure 8 — Detection delay: oracle, mismatched, GLR

![Gaussian mean detection delay comparison](results/6_gaussian_glr_comparison/02_delay_vs_actual_shift.png)

**Observation.** At actual shift 0.40, the fixed-design CUSUM requires **37.81** observations on average, versus **32.60** for GLR. When the actual shift reaches its assumed value 1.25, the fixed-design method and oracle perform similarly. Mean delay decreases as the actual shift increases.

**Inference.** **A seriously incorrect assumed post-change distribution causes a meaningful delay penalty.** For $\delta_a=0.40$, the wrongly designed Gaussian CUSUM has *negative* expected post-change LLR:

$$
E_{\delta_a}[\ell_{\delta_d}]
=\delta_d\delta_a-\frac{\delta_d^2}{2}
=(1.25)(0.40)-\frac{1.25^2}{2}=\boxed{-0.28125}.
$$

So evidence can reset even after a genuine weak change. **GLR reduces this particular mismatch penalty by estimating the magnitude**, but it is not universally better than a correctly specified oracle.

---

## 6. Part 5.6 — What changes when we use Poisson instead of Gaussian?

**This is a change in the *observation model*, not a change in our basic online decision rule.** For synthetic event counts, each observation is a nonnegative integer rather than a Gaussian-valued measurement:

$$
X_t\sim\begin{cases}
\operatorname{Pois}(\lambda_0),&t<\gamma,\\
\operatorname{Pois}(\lambda_1),&t\ge\gamma.
\end{cases}
$$

The likelihood increment must change to

$$
\ell_t=X_t\log\frac{\lambda_1}{\lambda_0}-(\lambda_1-\lambda_0),
$$

and the Poisson KL divergence is

$$
D\big(\operatorname{Pois}(\lambda_1)\Vert\operatorname{Pois}(\lambda_0)\big)
=\lambda_1\log\frac{\lambda_1}{\lambda_0}+\lambda_0-\lambda_1.
$$

**What did not change:** The CUSUM reset rule, false-alarm calibration, first-alarm definition, need for independent Monte Carlo trials and fairness criterion.

| Aspect | Gaussian model | Poisson event-count model |
|---|---|---|
| Observation | Continuous and may be negative | Nonnegative integer count |
| Normal baseline | $N(0,1)$ | $Pois(20)$ |
| Change magnitude | Mean shift $\delta$ | Rate increase $\lambda_1-20$ |
| Variance assumption | Fixed at 1 | Equal to mean under Poisson |
| Post-change evidence | $\delta X-\delta^2/2$ | $X\log(\lambda_1/20)-(\lambda_1-20)$ |
| Unknown post-change parameter | Estimated mean $\hat\delta$ | Estimated event rate $\hat\lambda$ |
| Fundamental CUSUM recursion | **Same** | **Same** |

**Interpretation.** Synthetic Poisson observations resemble **counts of arrivals per hypothetical time bin**, a more natural starting point for rate-based network surveillance. This does not prove actual traffic counts are independent or Poisson-distributed. Because the Gaussian and Poisson experiments use different KL divergences, changes and ARL targets, **their numerical delays should not be compared directly as evidence one distribution makes CUSUM inherently faster**.

### Synthetic Poisson demonstration: $Pois(20)\rightarrow Pois(27)$

Here $\gamma=501$ and the **uncalibrated demonstration** threshold is $b=8$. On this single path the first alarm was $T=504$, delay **3 bins**. Post-change KL information is about **1.103** per bin.

### Figure 9 — Synthetic network-event counts

![Simulated Poisson event counts](results/7_poisson_network_example/01_synthetic_event_counts.png)

**Observation.** The observed counts fluctuate around 20 before the change and around 27 afterward. The two count clouds still overlap: a benign bin can exceed some attack-period bins.

**Inference.** **A rate increase is statistical, not a guarantee that every new observation is large.** Accumulated likelihood evidence is a principled way to detect the distributional shift when the Poisson model is appropriate.

### Figure 10 — Poisson CUSUM alarm

![Poisson CUSUM on synthetic event counts](results/7_poisson_network_example/02_poisson_cusum_alarm.png)

**Observation.** The same CUSUM recursion now uses the Poisson LLR and crosses threshold 8 at observation 504, shortly after synthetic onset 501.

**Inference.** **Switching distributions changes the likelihood term but does not require inventing a new CUSUM algorithm.** The 3-bin delay is a *single uncalibrated example*; it is not the estimated mean delay or practical attack-detection latency.

### Poisson unknown-rate comparison

For actual rates $\lambda_a\in\{23,27,40\}$, compare oracle CUSUM, a fixed CUSUM designed for $\lambda_d=40$, and one-sided Poisson GLR with maximum candidate segment length **100**. The GLR estimates $\hat\lambda=\max(20,\overline X_{k:t})$ and scores each segment with

$$
G_{k:t}
=m\left[\hat\lambda\log\frac{\hat\lambda}{20}-\hat\lambda+20\right].
$$

Thresholds are separately calibrated toward $ARL_0\approx200$, independently verified using **650 benign runs** per configuration, and delays use **900 changed runs**.

| Actual rate | KL versus $Pois(20)$ | Oracle delay | Fixed wrong design | Poisson GLR |
|---:|---:|---:|---:|---:|
| 23 | 0.215 | **12.28** | **31.69** | **13.65** |
| 27 | 1.103 | 3.02 | 4.80 | 3.16 |
| 40 | 7.726 | 0.14 | 0.14 | 0.23 |

### Figure 11 — Verify achieved Poisson false-alarm ARLs

![Achieved false-alarm ARL for Poisson detectors](results/8_poisson_detector_comparison/01_poisson_achieved_arl.png)

**Observation.** Achieved benign ARLs fall roughly within 188–211, close to the nominal target of 200, with Monte Carlo uncertainty intervals.

**Inference.** **The delay results can be compared under similar—but not identical—false-alarm conditions.** Measuring achieved ARLs independently prevents an apparent detection advantage from being attributed entirely to the algorithm when thresholds differ in effective permissiveness.

### Figure 12 — Poisson oracle versus mismatched CUSUM versus GLR

![Poisson delay by synthetic changed event rate](results/8_poisson_detector_comparison/02_poisson_delay_vs_attack_rate.png)

**Observation.** For the subtle increase $20\rightarrow23$, mismatched CUSUM averages **31.69** observations of delay, compared with **12.28** for oracle CUSUM and **13.65** for GLR. All detectors are much quicker for $20\rightarrow40$. For the fixed design $\lambda_d=40$, post-change mean LLR under actual rate 23 is:

$$
E_{23}[\ell_{40}]
=23\log(40/20)-(40-20)
\approx\boxed{-4.06}.
$$

**Inference.** **Assuming an attack far stronger than the real one can make the expected evidence remain negative even after the change.** The large resulting mismatch penalty is partly recovered by GLR's estimation of $\lambda_1$. The rising Poisson KL information from 0.215 to 7.726 also explains why stronger count-rate changes tend to be detected faster. These are controlled synthetic observations, **not confirmed DDoS-performance measurements**.

---

## 7. Part 5.7 — Does the GLR need its entire history?

A one-sided Gaussian GLR at time $t$ scans candidate post-change segments and estimates the positive mean on each segment. We test bounded history windows $W\in\{10,25,50,100,200\}$ against a **true full-history reference** which scans every candidate since stream start.

For the straightforward implementation, the online work per observation scales as approximately $O(W)$ for fixed-window GLR, versus $O(t)$ for full history. A windowed detector also limits its recent-data storage, whereas a full-history method must retain sufficient historical information to evaluate all candidates.

All six detectors were separately calibrated toward $ARL_0\approx180$, checked on **750 fresh benign runs** and tested on **650 independent changed runs for each shift**. Runtime is a repeated, **single-stream serial execution benchmark** over 4,000 observations; results depend on the machine and implementation.

| GLR history | Achieved $ARL_0$ | Mean delay $\delta=0.40$ | Mean delay $\delta=0.75$ | Runtime per 4,000 observations |
|---|---:|---:|---:|---:|
| W = 10 | 174.4 | 33.49 | 10.68 | 29.6 ms |
| W = 25 | 165.8 | 29.63 | 10.12 | 31.9 ms |
| W = 50 | 168.3 | 27.94 | 10.07 | 36.0 ms |
| W = 100 | 162.6 | **27.14** | **9.94** | 39.7 ms |
| W = 200 | 183.5 | 28.36 | 10.41 | 52.7 ms |
| Full history | 192.5 | 28.43 | 10.44 | **266.2 ms** |

### Figure 13 — Actual false-alarm ARL by window size

![Verified GLR null ARL across windows](results/9_glr_window_tradeoff/01_achieved_arl_across_windows.png)

**Observation.** Verified ARL is approximately **163–192** rather than exactly 180 for every configuration. The full-history version has a stricter achieved ARL than W=100, and uncertainty bars show the limited precision of finite simulations.

**Inference.** **The 5.7 delay curves are an informative sensitivity analysis, not an exactly equal-FAR optimum comparison.** In particular, one cannot credit all of W=100's advantage over the full-history version to its window length when their achieved false-alarm constraints differ.

### Figure 14 — Window size versus detection delay

![GLR window length and two Gaussian shifts](results/9_glr_window_tradeoff/02_delay_vs_window.png)

**Observation.** For the weaker $\delta=0.40$ change, delay falls from **33.49** at W=10 to about **27–28** around W=50–100; increasing to W=200 or full history does **not** improve the measured delay. For the stronger $\delta=0.75$ change, all configurations lie roughly around 10 observations, with smaller differences.

**Inference.** **Very short windows may discard evidence needed for weak changes. Once a window is sufficiently long, additional history can provide diminishing benefit.** The apparent best window depends on shift strength, threshold calibration, random uncertainty and the tested model. We have not proven W=100 is universally optimal.

### Figure 15 — Window size versus actual computation time

![Measured runtime of windowed and full-history Gaussian GLR](results/9_glr_window_tradeoff/03_runtime_vs_window.png)

**Observation.** The full-history scan required approximately **266 ms for 4,000 observations**, compared with **30–53 ms** for bounded windows. Finite-window runtime generally increased with window size, though the smallest differences were affected by measurement noise.

**Inference.** **Finite-window GLR can provide a substantial computational saving without an equally large loss in detection performance for these synthetic settings.** The measured timings are benchmark-specific and should not be interpreted as production network throughput or a hardware-independent speedup theorem.

---

## 8. Research conclusions to discuss with the professor

| Question | Key observation | **Supported inference** |
|---|---|---|
| Can Gaussian CUSUM detect a mean shift? | Individual seeded trajectories cross after onset. | **CUSUM accumulates evidence; single paths show mechanism, not average performance.** |
| How do false alarms respond to thresholds? | $ARL_0$ grows from 149 to 3,624 for thresholds 3–6. | **A fair delay comparison must control false alarms.** |
| Does KL explain delay? | Fitted slope 3.508, theory 3.556, but levels differ. | **Information scaling describes the leading trend; finite-threshold errors matter.** |
| What if the Gaussian shift is unknown? | Wrong design 37.81 vs GLR 32.60 at $\delta=0.40$. | **Online parameter estimation can reduce model-mismatch delay.** |
| What changes with Poisson event counts? | Same CUSUM recursion; a count-specific LLR and KL. | **Detector principle is distribution-agnostic only after specifying a valid likelihood.** |
| How does unknown count intensity affect delay? | $20\rightarrow23$: 31.69 wrong design vs 13.65 GLR. | **GLR is more robust to this specific strong-to-weak attack mismatch.** |
| Does full-history GLR offer clear gains? | Full history takes 266 ms/4,000 points, with delays comparable to mid-sized windows. | **A finite candidate window may be a worthwhile computational trade-off.** |

### Essential limitations

The simulated observations are **IID Gaussian or IID Poisson**, not measured network-security data. Poisson arrivals are an idealized rate model; real traffic may be overdispersed, correlated, seasonal or bursty. Our GLR comparisons use finite Monte Carlo runs, **approximately matched** achieved ARLs and positive-change assumptions. The runtime comparison is implementation- and hardware-dependent. The KL delay prediction is an asymptotic theoretical scale, not a finite-threshold equality. **No cybersecurity effectiveness, real-data generalization, universal GLR superiority or new optimality theorem is claimed.**
