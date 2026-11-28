"""Detection-delay analysis of the CV runs (reads results/cv/<run>/, trains nothing).

Matched false alarms: each method is taken at its LOOSEST train-calibrated target whose measured
FA/h on the test days (mean over seeds) is <= 1.  Per episode: detected = majority vote over seeds,
delay = median over the seeds that detected it (clipped at 0: pre_tol allows an alarm up to one bin
before the labelled start).

Outputs
  results/cv/delay_<run>.csv        per method: detected, median / mean delay, caught within 1/5/15 min
  results/cv/delay_tests.csv        paired Wilcoxon signed-rank tests on episodes BOTH methods detect
  results/cv/delay_tests.md
Usage: python src/delay_analysis.py [runs...]
"""
import os, sys
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(__file__))
from common import RES

RUNS = ["pcap10_static_lodo", "pcap10_adaptive_lodo", "pcap60_static_lodo", "pcap60_adaptive_lodo",
        "pcap1_static_lodo", "pcap10_static_forward"]
PAIRS = [("LSTM-CUSUM", "CUSUM"), ("LSTM-Shiryaev-Roberts", "Shiryaev-Roberts"),
         ("LSTM-GLR-CUSUM", "GLR-CUSUM"), ("LSTM-Shewhart", "Shewhart"),
         ("LSTM-CUSUM", "AR-CUSUM"), ("AR-CUSUM", "CUSUM"),
         ("GLR-CUSUM", "CUSUM"), ("LSTM-GLR-CUSUM", "LSTM-CUSUM")]


def matched(ops, per, m, budget=1.0):
    fa = ops[ops.method == m].groupby("target_fa").fa_per_hour.mean()
    ok = [t for t in fa.index if fa[t] <= budget + 1e-9]
    if not ok:
        return None, None
    t = max(ok)
    q = per[(per.method == m) & (per.calib == "train-cal") & (per.target_fa == t)].copy()
    q["key"] = q.day + "|" + q.label + "|" + q.flows.astype(str)
    e = q.groupby("key").agg(det=("detected", "mean"), delay=("delay_s", "median"))
    e["det"] = e.det >= 0.5
    e.loc[~e.det, "delay"] = np.nan
    e["delay"] = e.delay.clip(lower=0)
    return e, fa[t]


def analyse(run):
    d = os.path.join(RES, "cv", run)
    ops = pd.read_csv(os.path.join(d, "operating_points.csv"))
    per = pd.read_csv(os.path.join(d, "per_episode.csv"))
    rows, E = [], {}
    for m in sorted(per.method.unique()):
        e, fa = matched(ops, per, m)
        if e is None:
            rows.append(dict(method=m, FA_per_h="n/r")); continue
        E[m] = e
        dl = e.delay.dropna()
        rows.append(dict(method=m, FA_per_h=round(fa, 2), detected=int(e.det.sum()), n_episodes=len(e),
                         median_delay_s=dl.median(), mean_delay_s=round(dl.mean(), 0),
                         within_1min=int((dl <= 60).sum()), within_5min=int((dl <= 300).sum()),
                         within_15min=int((dl <= 900).sum())))
    T = pd.DataFrame(rows).sort_values(["within_5min", "detected"], ascending=False)
    T.to_csv(os.path.join(RES, "cv", f"delay_{run}.csv"), index=False)
    tests = []
    for a, b in PAIRS:
        if a not in E or b not in E:
            continue
        j = E[a].index.intersection(E[b].index)
        both = E[a].det.loc[j] & E[b].det.loc[j]
        da, db = E[a].delay.loc[j][both], E[b].delay.loc[j][both]
        diff = (da - db).values
        n_a, n_b, n_tie = int((diff < 0).sum()), int((diff > 0).sum()), int((diff == 0).sum())
        if n_a + n_b == 0:
            p = 1.0
        else:
            p = float(wilcoxon(da.values, db.values, zero_method="wilcox").pvalue)
        tests.append(dict(run=run, A=a, B=b, both_detected=int(both.sum()), A_faster=n_a, B_faster=n_b,
                          ties=n_tie, median_A_s=float(np.median(da)) if len(da) else np.nan,
                          median_B_s=float(np.median(db)) if len(db) else np.nan,
                          median_diff_A_minus_B_s=float(np.median(diff)) if len(diff) else np.nan,
                          p_value=round(p, 4)))
    tests = pd.DataFrame(tests)
    # Holm correction within the run
    if len(tests):
        order = np.argsort(tests.p_value.values)
        k = len(tests); adj = np.empty(k); run_max = 0
        for r, i in enumerate(order):
            run_max = max(run_max, min(1.0, (k - r) * tests.p_value.values[i]))
            adj[i] = run_max
        tests["p_holm"] = np.round(adj, 4)
    return T, tests


if __name__ == "__main__":
    runs = sys.argv[1:] or RUNS
    allt = []
    for r in runs:
        T, t = analyse(r)
        allt.append(t)
        print(f"=== {r}\n", t.to_string(index=False), flush=True)
    A = pd.concat(allt, ignore_index=True)
    A.to_csv(os.path.join(RES, "cv", "delay_tests.csv"), index=False)
    md = ["# Paired detection-delay tests (Wilcoxon signed-rank, episodes both methods detect)\n",
          "Each method at its loosest train-cal threshold with measured FA/h <= 1. "
          "A_faster / B_faster / ties = number of commonly detected episodes. "
          "p_holm = Holm-corrected within each run.\n"]
    for r, g in A.groupby("run", sort=False):
        md += [f"\n## {r}\n", g.drop(columns="run").to_markdown(index=False)]
    open(os.path.join(RES, "cv", "delay_tests.md"), "w").write("\n".join(md))
