"""Merge classical + new contestants into the comparison tables (plan_next_steps.md §6.3-6.5).

Sources per (scale, variant):
  R1: results/real/<scale>_<variant>/          (12 classical, run_real.py)
      results/real/<scale>_<variant>_cmpR1/    (AR-*, BOCPD, LSTM-* trained on Monday)
  R2: results/real/<scale>_<variant>_cmpR2/    (everything refit leave-one-day-out on benign bins)
Outputs: results/compare/C1_<scale>.csv and .md, plus C5 paired tests vs the best classical method.
Usage: python src/compare_summary.py pcap10 [flow60 pcap1]
"""
import os, sys
import numpy as np
import pandas as pd
from scipy.stats import binomtest
sys.path.insert(0, os.path.dirname(__file__))
from common import RES

NONPAR = ("NP-CUSUM", "Binary-CUSUM", "Kernel-CUSUM", "NUNC", "NEWMA")


def group(m):
    if m.startswith("LSTM-"):
        return "ML (learned f0)"
    if m.startswith("AR-"):
        return "classical, AR"
    if m.startswith("BOCPD"):
        return "classical, Bayesian"
    if m.startswith(NONPAR):
        return "classical, non-parametric"
    return "classical, IID"


def load(scale, variant, regime):
    dirs = [f"{scale}_{variant}", f"{scale}_{variant}_cmpR1"] if regime == "R1" else [f"{scale}_{variant}_cmpR2"]
    ops, per, rt = [], [], []
    for d in dirs:
        p = os.path.join(RES, "real", d)
        if not os.path.exists(os.path.join(p, "operating_points.csv")):
            continue
        ops.append(pd.read_csv(os.path.join(p, "operating_points.csv")))
        per.append(pd.read_csv(os.path.join(p, "per_episode.csv")))
        rt.append(pd.read_csv(os.path.join(p, "runtime.csv")))
    if not ops:
        return None
    return pd.concat(ops), pd.concat(per), pd.concat(rt).drop_duplicates("method", keep="last")


def table(scale, variant, regime):
    r = load(scale, variant, regime)
    if r is None:
        return None, None
    ops, per, rt = r
    rows = []
    for m, o in ops.groupby("method"):
        row = dict(method=m, group=group(m), regime=regime, variant=variant)
        for t in (0.5, 1.0, 2.0):
            x = o[(o.calib == "oracle-test") & (o.target_fa == t)]
            row[f"det@{t:g}"] = int(x.n_detected.iloc[0]) if len(x) else 0
            if t == 1.0:
                row["med_delay_s@1"] = float(x.median_delay_s.iloc[0]) if len(x) else np.nan
        x = o[(o.calib == "monday") & (o.target_fa == 1.0)]
        row["monday_FA/h"] = float(x.fa_per_hour.iloc[0]) if len(x) else np.nan
        row["monday_det"] = int(x.n_detected.iloc[0]) if len(x) else np.nan
        u = rt[rt.method == m]
        row["us/sample"] = float(u.us_per_sample.iloc[0]) if len(u) else np.nan
        rows.append(row)
    T = pd.DataFrame(rows).sort_values(["det@1", "med_delay_s@1"], ascending=[False, True])
    P = per[(per.calib == "oracle-test") & (per.target_fa == 1.0)]
    return T, P


def mcnemar(P, a, b):
    """Exact McNemar test on per-episode detected/missed (oracle threshold, FA <= 1/h)."""
    A = P[P.method == a].set_index(["day", "label", "flows"]).detected
    B = P[P.method == b].set_index(["day", "label", "flows"]).detected
    j = A.index.intersection(B.index)
    A, B = A.loc[j].astype(bool), B.loc[j].astype(bool)
    n01, n10 = int((~A & B).sum()), int((A & ~B).sum())
    p = binomtest(n10, n10 + n01, 0.5).pvalue if n10 + n01 else 1.0
    return dict(a=a, b=b, a_only=n10, b_only=n01, both=int((A & B).sum()), p_value=round(p, 4))


def main(scales):
    out = os.path.join(RES, "compare"); os.makedirs(out, exist_ok=True)
    for scale in scales:
        Ts, tests = [], []
        for regime in ("R1", "R2"):
            for variant in ("static", "adaptive"):
                T, P = table(scale, variant, regime)
                if T is None:
                    continue
                Ts.append(T)
                ml = T[T.group.str.startswith("ML")]
                cl = T[~T.group.str.startswith("ML")]
                if len(ml) and len(cl):
                    best_ml, best_cl = ml.iloc[0].method, cl.iloc[0].method
                    tests.append(dict(regime=regime, variant=variant, **mcnemar(P, best_ml, best_cl)))
        if not Ts:
            continue
        T = pd.concat(Ts)
        T.to_csv(os.path.join(out, f"C1_{scale}.csv"), index=False)
        md = [f"# {scale}: learned f0 (LSTM) vs classical — all at matched FA/h\n",
              "det@x = episodes (of 20) detected at the best threshold with FA <= x/h on the test days "
              "(oracle frontier); monday_* = threshold calibrated on held-out Monday for 1 FA/h.\n"]
        for (reg, var), t in T.groupby(["regime", "variant"], sort=False):
            md.append(f"\n## {reg}, {var}\n\n" + t.drop(columns=["regime", "variant"]).round(2).to_markdown(index=False) + "\n")
        if tests:
            md.append("\n## Paired McNemar test: best ML vs best classical (per-episode detected, FA <= 1/h)\n\n"
                      + pd.DataFrame(tests).to_markdown(index=False) + "\n")
            pd.DataFrame(tests).to_csv(os.path.join(out, f"C5_mcnemar_{scale}.csv"), index=False)
        open(os.path.join(out, f"C1_{scale}.md"), "w").write("\n".join(md))
        print("\n".join(md))


if __name__ == "__main__":
    main(sys.argv[1:] or ["pcap10"])
