"""Summary of the day-wise CV runs (run_cv.py) -> results/cv/summary_<run>.md, frontier.png.

HEADLINE METRIC — detections at EQUAL MEASURED false-alarm rate.
  run_cv calibrates every method on its TRAINING days for 10 FA/h targets (0.1 .. 5).  Each target
  gives one point (FA/h measured on the test days, episodes detected).  The points form the
  train-calibrated trade-off curve; a non-decreasing (isotonic) fit in log(FA/h) is read off at
  measured FA/h = 0.5, 1, 2.  No test data is used to pick anything; methods that overshoot their
  false-alarm budget are compared at the false-alarm rate they actually produced.
SECONDARY
  * train-cal @ target 1 FA/h: what a deployment calibrated for 1/h would really get (FA/h, delay)
  * oracle: best single threshold chosen on the pooled test days (labelled as such; not an upper
    bound on per-fold thresholds)
Uncertainty: 95 % bootstrap CI over the 20 episodes (2000 resamples; the interpolation is redone in
every resample).  LSTM: mean ± sd over 5 seeds; per-episode = majority vote over seeds.
Pre-specified paired tests (exact McNemar, per episode) at MATCHED FA: each method at its loosest\ntrain-cal target whose measured FA/h <= 1.  Points below a method's lowest measured FA/h are n/r.
Usage: python src/cv_summary.py pcap10_static_lodo [more runs]
"""
import os, sys, json
import numpy as np
import pandas as pd
from scipy.stats import binomtest
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from common import RES

GROUPS = {"DoS Hulk": "flood", "DDoS": "flood", "DoS GoldenEye": "flood", "PortScan": "scan",
          "FTP-Patator": "brute force", "SSH-Patator": "brute force", "Web-Brute Force": "brute force",
          "DoS slowloris": "slow DoS", "DoS Slowhttptest": "slow DoS", "Bot": "stealthy",
          "Infiltration": "stealthy", "Heartbleed": "stealthy", "Web-Sql Injection": "stealthy",
          "Web-XSS": "stealthy"}
GROUP_ORDER = ["flood", "scan", "brute force", "slow DoS", "stealthy"]
PAIRS = [("LSTM-CUSUM", "CUSUM"), ("LSTM-CUSUM", "AR-CUSUM"), ("LSTM-CUSUM", "LSTM-Shewhart"),
         ("AR-CUSUM", "CUSUM"), ("LSTM-Shiryaev-Roberts", "Shiryaev-Roberts")]
EQ_FA = (0.5, 1.0, 2.0, 5.0)
FLOOR = 0.02          # FA/h below this is treated as 0.02 for the log interpolation


def family(m):
    if m.startswith("LSTM-"):
        return "ML: LSTM forecaster"
    if "unsup" in m:
        return "ML: autoencoder"
    if m.startswith("AR-"):
        return "classical: AR-whitened"
    if m.startswith("BOCPD"):
        return "classical: Bayesian"
    if m.startswith(("NP-CUSUM", "Binary-CUSUM", "Kernel-CUSUM", "NUNC", "NEWMA")):
        return "classical: non-parametric"
    return "classical: IID"


def reach(fa, x):
    """'nr' if x is below the lowest measured FA/h (the train-calibrated thresholds never got that
    quiet: extrapolating would be optimistic), 'lb' if above the highest (flat = lower bound), else 'ok'."""
    fa = np.asarray(fa, float)
    return "nr" if x < fa.min() - 1e-9 else ("lb" if x > fa.max() + 1e-9 else "ok")


def interp(fa, det, x):
    """Detections at measured FA/h = x.  Calibration noise means a looser target does not always give
    a higher measured FA/h, so the raw points can zig-zag.  We fit a NON-DECREASING curve
    (isotonic regression = averaging violations, not taking the best point) in log FA/h, then
    interpolate linearly; flat outside the measured range."""
    from sklearn.isotonic import IsotonicRegression
    f = np.log(np.maximum(np.asarray(fa, float), FLOOR))
    d = np.asarray(det, float)
    fit = IsotonicRegression(increasing=True, out_of_bounds="clip").fit(f, d)
    return float(fit.predict([np.log(max(x, FLOOR))])[0])


def select_episodes(ops, per, fr, episodes=20):
    """Pick the episode set to summarise.
    20: the 20 main episodes.  Result folders written with --episodes all (they have a `main`
        column) are filtered to main rows; their original n_detected / n_episodes / median_delay_s
        columns already hold the 20-episode values.  Key day|label|flows, as in the original
        summaries (keeps the episode order, hence the bootstrap resamples, identical).
    27: every labelled episode (needs a folder written with --episodes all); key day|label|s."""
    per = per.copy()
    if episodes == 20:
        if "main" in per.columns:
            per = per[per["main"].astype(str) == "True"].copy()
        per["key"] = per.day + "|" + per.label + "|" + per.flows.astype(str)
        return ops, per, fr
    if "n_detected_27" not in ops.columns:
        raise SystemExit("--episodes 27 needs a run written with run_cv.py --episodes all")
    per["key"] = per.day + "|" + per.label + "|" + per.s.astype(int).astype(str)
    ops = ops.assign(n_detected=ops.n_detected_27, n_episodes=ops.n_episodes_27,
                     median_delay_s=ops.median_delay_s_27)
    fr = fr.assign(n_detected=fr.n_detected_27, median_delay_s=fr.median_delay_s_27)
    return ops, per, fr


def det_matrix(per, method):
    """episodes x targets boolean matrix (majority vote over seeds), index = episode key."""
    P = per[(per.method == method) & (per.calib == "train-cal")].copy()
    if "key" not in P.columns:
        P["key"] = P.day + "|" + P.label + "|" + P.flows.astype(str)
    M = P.groupby(["key", "target_fa"]).detected.mean().unstack("target_fa") >= 0.5
    D = P.groupby(["key", "target_fa"]).delay_s.median().unstack("target_fa")
    return M.sort_index(), D.sort_index()


def root_dir(root):
    """--root: a folder name under results/ or an absolute path."""
    return root if os.path.isabs(root) else os.path.join(RES, root)


def summarise(run, root="cv", episodes=20):
    base = root_dir(root)
    sfx = "" if (root == "cv" and episodes == 20) else f"_{episodes}"   # default names unchanged
    d = os.path.join(base, run)
    ops = pd.read_csv(os.path.join(d, "operating_points.csv"))
    per = pd.read_csv(os.path.join(d, "per_episode.csv"))
    fr = pd.read_csv(os.path.join(d, "frontier.csv"))
    rt = pd.read_csv(os.path.join(d, "runtime.csv"))
    info = json.load(open(os.path.join(d, "info.json"))) if os.path.exists(os.path.join(d, "info.json")) else {}
    ops, per, fr = select_episodes(ops, per, fr, episodes)
    frag = set(per.loc[per["main"].astype(str) == "False", "key"]) if (episodes == 27) else set()
    rng = np.random.default_rng(0)
    n_ep = int(ops.n_episodes.max())
    boot_idx = [rng.integers(0, n_ep, n_ep) for _ in range(2000)]
    rows, curves = [], {}
    for m, g in ops.groupby("method"):
        seeded = g.seed.notna().any()
        row = dict(method=m, family=family(m), seeds=int(g.seed.nunique()) if seeded else 1)
        # equal measured FA: per seed, interpolate on that seed's train-cal curve
        for x in EQ_FA:
            segs = [gs for _, gs in (g.groupby("seed") if seeded else [(None, g)])]
            st = [reach(gs.fa_per_hour.values, x) for gs in segs]
            vals = [interp(gs.fa_per_hour.values, gs.n_detected.values, x) for gs in segs]
            if "nr" in st:      # not reachable in at least one seed -> no honest value
                row[f"_eq{x:g}"] = -1.0
                row[f"det @ {x:g} FA/h"] = f"n/r (min {min(gs.fa_per_hour.min() for gs in segs):.1f})"
                continue
            row[f"_eq{x:g}"] = float(np.mean(vals))
            row[f"det @ {x:g} FA/h"] = ("≥" if "lb" in st else "") + f"{np.mean(vals):.1f}" + (f" ± {np.std(vals):.1f}" if seeded else "")
        # bootstrap CI of det @ 1 FA/h (pooled curve: FA averaged over seeds, episodes majority-voted)
        M, D = det_matrix(per, m)
        fa_by_t = g.groupby("target_fa").fa_per_hour.mean().reindex(M.columns).values
        A = M.values.astype(float)
        if row["_eq1"] < 0:
            row["95% CI @1"] = "n/r"
        else:
            bs = [interp(fa_by_t, A[ix].sum(0), 1.0) for ix in boot_idx]
            row["95% CI @1"] = f"[{np.percentile(bs, 2.5):.0f}, {np.percentile(bs, 97.5):.0f}]"
        x1 = g[g.target_fa == 1.0]
        row["train-cal@1: det"] = f"{x1.n_detected.mean():.1f}" if seeded else f"{x1.n_detected.mean():.0f}"
        row["train-cal@1: FA/h"] = round(x1.fa_per_hour.mean(), 2)
        row["train-cal@1: median delay s"] = round(x1.median_delay_s.mean(), 0)
        f = fr[fr.method == m]
        best = [fs[fs.fa_per_hour <= 1.0].n_detected.max() if (fs.fa_per_hour <= 1.0).any() else 0
                for _, fs in (f.groupby("seed") if seeded else [(None, f)])]
        row["oracle 1-threshold det@1"] = round(float(np.mean(best)), 1)
        row["µs/sample"] = round(rt[rt.method == m].us_per_sample.mean(), 1)
        rows.append(row)
        curves[m] = g.groupby("target_fa")[["fa_per_hour", "n_detected"]].mean().sort_values("fa_per_hour")
    T = pd.DataFrame(rows).sort_values(["_eq1", "_eq0.5"], ascending=False)
    cols = ["method", "family", "det @ 0.5 FA/h", "det @ 1 FA/h", "95% CI @1", "det @ 2 FA/h", "det @ 5 FA/h",
            "train-cal@1: det", "train-cal@1: FA/h", "train-cal@1: median delay s",
            "oracle 1-threshold det@1", "µs/sample"]
    # paired tests at train-cal target 1
    def matched(m, budget=1.0):
        """per-episode detections at the loosest train-cal target whose (seed-averaged) measured
        FA/h on the test days is <= budget; None if no target meets the budget."""
        M = det_matrix(per, m)[0]
        fa = ops[ops.method == m].groupby("target_fa").fa_per_hour.mean()
        okt = [t for t in M.columns if fa.get(t, np.inf) <= budget + 1e-9]
        return (M[max(okt)], max(okt), fa[max(okt)]) if okt else (None, None, None)
    tests = []
    for a, b in PAIRS:
        if a in curves and b in curves:
            (Ma, ta, fa_a), (Mb, tb, fa_b) = matched(a), matched(b)
            if Ma is None or Mb is None:
                tests.append(dict(A=a, B=b, A_only="n/r" if Ma is None else "", B_only="n/r" if Mb is None else "",
                                  both="", p_value=np.nan, FA_A=fa_a, FA_B=fa_b)); continue
            j = Ma.index.intersection(Mb.index)
            va, vb = Ma.loc[j], Mb.loc[j]
            n10, n01 = int((va & ~vb).sum()), int((~va & vb).sum())
            p = binomtest(n10, n10 + n01, 0.5).pvalue if n10 + n01 else 1.0
            tests.append(dict(A=a, B=b, A_only=n10, B_only=n01, both=int((va & vb).sum()), p_value=round(p, 3),
                              FA_A=round(fa_a, 2), FA_B=round(fa_b, 2)))
    # per attack group at train-cal target 1
    G = []
    for m in T.method:
        v, t, fa = matched(m)
        if v is None:
            G.append(dict(method=m, **{gname: "n/r" for gname in GROUP_ORDER}, FA="n/r")); continue
        lab = v.index.str.split("|").str[1].map(GROUPS)
        fcol = {}
        if frag:                          # 27 mode: fragments stay in their label's group, plus this column
            isf = v.index.isin(list(frag))
            fcol = {f"fragments ({len(frag)})": f"{int(v[isf].sum())}/{int(isf.sum())}"}
        G.append(dict(method=m, **{gname: f"{int(v[lab == gname].sum())}/{int((lab == gname).sum())}"
                                   for gname in GROUP_ORDER}, **fcol, total=int(v.sum()), FA=round(fa, 2)))
    G = pd.DataFrame(G)
    # figure: train-calibrated curves
    fig, ax = plt.subplots(figsize=(7.8, 4.8))
    show = [m for m in ["LSTM-CUSUM", "LSTM-Shiryaev-Roberts", "LSTM-Shewhart", "AR-CUSUM", "CUSUM",
                        "Shiryaev-Roberts", "GLR-CUSUM", "NUNC-Local", "Kernel-CUSUM", "BOCPD",
                        "AE + CUSUM (unsup.)"] if m in curves]
    for m in show:
        c = curves[m]
        ax.plot(np.maximum(c.fa_per_hour, FLOOR), c.n_detected, marker="o", ms=3,
                lw=2.0 if m.startswith("LSTM") else 1.1, ls="-" if m.startswith("LSTM") else "--",
                label=m)
    for x in EQ_FA:
        ax.axvline(x, color="0.75", ls=":", lw=1)
    ax.set_xscale("log"); ax.set_xlabel("false alarms per benign hour, measured on the test days")
    ax.set_ylabel(f"episodes detected (of {n_ep})")
    ax.set_title(f"{run}: train-calibrated trade-off (each point = one FA/h target)")
    ax.legend(fontsize=7, frameon=False, ncol=2); fig.tight_layout()
    fig.savefig(os.path.join(d, f"tradeoff_traincal{sfx}.png"), dpi=150); plt.close(fig)
    md = [f"# Day-wise CV: `{run}`\n",
          f"Folds (test ← train): {[(a, b) for a, b in info.get('folds', [])]}  \n"
          f"Calibration: {info.get('cal_frac')} of each training day (rotating chunk), embargo "
          f"{info.get('embargo_min')} min · split checks: **{info.get('split_checks')}** · causality checks: "
          f"**{'all passed' if all(info.get('causal', {}).values()) else 'FAILED'}** · run time {info.get('minutes')} min\n",
          f"**det @ x FA/h** = episodes detected (of {n_ep}) at a *measured* false-alarm rate of x per benign test "
          "hour, read off each method's train-calibrated curve (thresholds from training days only). "
          "**train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. "
          "**oracle** = best single threshold on the pooled test days (reference only). "
          "**n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h "
          "(min shown); **≥** = beyond the loosest measured point, value is a lower bound.\n",
          T[cols].to_markdown(index=False),
          "\n## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)\n",
          pd.DataFrame(tests).to_markdown(index=False) if tests else "(n/a)",
          "\n## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)\n", G.to_markdown(index=False)]
    if info.get("lstm"):
        L = pd.DataFrame(info["lstm"]).T
        md += ["\n## LSTM models (one per fold × seed; selected by validation NLL on training data)\n",
               L.to_markdown()]
    open(os.path.join(base, f"summary_{run}{sfx}.md"), "w").write("\n".join(md))
    T.to_csv(os.path.join(d, f"summary_table{sfx}.csv"), index=False)
    print("\n".join(md[:5]))
    return T


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--root", default="cv", help="folder under results/ or an absolute path (default cv)")
    ap.add_argument("--episodes", type=int, choices=[20, 27], default=20)
    a = ap.parse_args()
    for r in a.runs or ["pcap10_static_lodo"]:
        summarise(r, a.root, a.episodes)
