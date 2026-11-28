"""Example 1: Gaussian CUSUM from N(0,1) to N(0.75,1).

Run: python 1_gaussian_eg1.py
Creates three figures in results/1_gaussian_eg1/.
Self-contained: no internal modules or configuration files are required.
Parts 5.1 and 5.2 ONLY: one changed path + one normal path, NOT Monte Carlo.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# ----- Research choices (edit these to try a different illustrative example) -----
N = 1000
GAMMA = 501                # 1-based index of FIRST changed observation
MU0 = 0.0
MU1 = 0.75                # known post-change mean (not estimated by this detector)
SIGMA = 1.0                # common STANDARD DEVIATION, not variance
THRESHOLD = 8.0            # illustration ONLY: not FAR / ARL calibrated
MASTER_SEED = 20261012
RESULTS = Path(__file__).resolve().parent / "results" / "1_gaussian_eg1"


def make_data():
    """Two independent seeded paths. Same seeds as the original validated package."""
    children = np.random.SeedSequence(MASTER_SEED).spawn(2)
    seeds = [int(c.generate_state(1, dtype=np.uint64)[0]) for c in children]
    changed_rng = np.random.default_rng(seeds[0])
    normal_rng = np.random.default_rng(seeds[1])
    changed = np.empty(N, dtype=float)
    changed[:GAMMA-1] = changed_rng.normal(MU0, SIGMA, GAMMA-1)
    changed[GAMMA-1:] = changed_rng.normal(MU1, SIGMA, N-GAMMA+1)
    normal = normal_rng.normal(MU0, SIGMA, N)
    return changed, normal


def run_cusum(observations):
    """Gaussian log LR followed by Page's known-parameter CUSUM recursion."""
    delta = MU1 - MU0
    log_lr = delta / SIGMA**2 * (observations - (MU0+MU1)/2)
    statistic = np.empty(len(log_lr), dtype=float)
    current = 0.0
    first_alarm = None
    for index, evidence in enumerate(log_lr, start=1):
        current = max(0.0, current + float(evidence))
        statistic[index-1] = current
        if first_alarm is None and current >= THRESHOLD:
            first_alarm = index
    return log_lr, statistic, first_alarm


def validate_math(log_lr, statistic, alarm):
    """Validate against the independently expressed prefix-minimum definition."""
    cumulative = np.concatenate(([0.0], np.cumsum(log_lr)))
    reference = cumulative[1:] - np.minimum.accumulate(cumulative)[1:]
    np.testing.assert_allclose(statistic, reference, atol=1e-10, rtol=1e-10)
    crossing = np.flatnonzero(statistic >= THRESHOLD)
    expected_alarm = int(crossing[0]+1) if len(crossing) else None
    assert alarm == expected_alarm
    assert np.min(statistic) >= 0.0


def save_figure(fig, name):
    if name not in {'01_observations.png','02_cusum_with_change.png'}:
        plt.close(fig)
        return
    fig.tight_layout(pad=1.4)
    fig.savefig(RESULTS / name, dpi=170, bbox_inches="tight")
    plt.close(fig)


def format_axes(ax):
    ax.grid(alpha=0.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def make_plots(changed, llr, cusum, alarm, normal, normal_llr, normal_cusum, normal_alarm):
    t = np.arange(1, N+1)
    # 1: raw observations show considerable overlap even when distributions differ
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.plot(t, changed, linewidth=0.85, alpha=0.8, label="One simulated path")
    ax.axvline(GAMMA, linestyle="--", linewidth=1.5, label=f"True change at gamma={GAMMA}")
    ax.axhline(MU0, linestyle=":", linewidth=1.2, label=f"Normal mean = {MU0:g}")
    ax.axhline(MU1, linestyle=":", linewidth=1.2, label=f"Changed mean = {MU1:g}")
    ax.set(title="Plot 1: Gaussian observations (attack onset is known only for scoring)",
           xlabel="Observation number", ylabel="Observed X(t)")
    ax.legend(fontsize=8, ncol=2, loc="upper left")
    format_axes(ax)
    save_figure(fig, "01_observations.png")

    # 2: CUSUM change path + true onset + first threshold crossing
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.plot(t, cusum, linewidth=1.25, label="CUSUM W(t)")
    ax.axvline(GAMMA, linestyle=":", linewidth=1.5, label=f"True change gamma={GAMMA}")
    ax.axhline(THRESHOLD, linestyle="--", linewidth=1.6, label=f"Threshold b={THRESHOLD:g}")
    if alarm is not None:
        ax.scatter([alarm], [cusum[alarm-1]], s=65, zorder=5, label=f"FIRST alarm T={alarm}")
    ax.set(title="Plot 2: CUSUM statistic on the changed data",
           xlabel="Observation number", ylabel="CUSUM W(t)")
    ax.legend(fontsize=8, ncol=2, loc="upper left")
    format_axes(ax)
    save_figure(fig, "02_cusum_with_change.png")

    # 3: a different, all-normal path (this is NOT an ARL estimate)
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.plot(t, normal_cusum, linewidth=1.2, label="CUSUM W(t), no attack")
    ax.axhline(THRESHOLD, linestyle="--", linewidth=1.6, label=f"Threshold b={THRESHOLD:g}")
    if normal_alarm is not None:
        ax.scatter([normal_alarm], [normal_cusum[normal_alarm-1]], s=65, zorder=5,
                   label=f"FIRST false alarm T={normal_alarm}")
    ax.set(title="Plot 3: One normal-only CUSUM path (not a FAR measurement)",
           xlabel="Observation number", ylabel="CUSUM W(t)")
    ax.legend(fontsize=8, loc="upper left")
    format_axes(ax)
    save_figure(fig, "03_cusum_no_change.png")


def main():
    assert N >= 2 and 1 <= GAMMA <= N and SIGMA > 0 and MU0 != MU1 and THRESHOLD > 0
    RESULTS.mkdir(parents=True, exist_ok=True)
    for obsolete in ("04_llr_theory_vs_observed.png", "trace.csv"):
        (RESULTS / obsolete).unlink(missing_ok=True)
    changed, normal = make_data()
    llr, cusum, alarm = run_cusum(changed)
    normal_llr, normal_cusum, normal_alarm = run_cusum(normal)
    validate_math(llr, cusum, alarm)
    validate_math(normal_llr, normal_cusum, normal_alarm)
    make_plots(changed, llr, cusum, alarm, normal, normal_llr, normal_cusum, normal_alarm)
    kl = (MU1-MU0)**2/(2*SIGMA**2)
    delay = None if alarm is None or alarm < GAMMA else alarm-GAMMA
    print("===========================================================")
    print("Gaussian CUSUM — ONE seeded demonstration (Parts 5.1–5.2)")
    print(f"Means: {MU0} -> {MU1}, sigma={SIGMA}, gamma={GAMMA}, threshold={THRESHOLD}")
    print(f"KL information per observation = {kl:.6f}")
    print(f"Theoretical E0[LLR] = {-kl:+.6f}; observed = {np.mean(llr[:GAMMA-1]):+.6f}")
    print(f"Theoretical E1[LLR] = {kl:+.6f}; observed = {np.mean(llr[GAMMA-1:]):+.6f}")
    print(f"First changed-path alarm = {alarm}; one-path detection delay = {delay}")
    print(f"One normal-only path first alarm = {normal_alarm}")
    print("No ARL/FAR/CADD estimates: these require Monte Carlo in Part 5.3.")
    print(f"Plots: {RESULTS}")
    print("Mathematical cross-check: PASS")
    print("===========================================================")


if __name__ == "__main__":
    main()
