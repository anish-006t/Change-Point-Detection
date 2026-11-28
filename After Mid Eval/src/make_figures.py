"""Figures for the report (matplotlib, static PNG)."""
import os, sys, pickle
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from common import RES, load_scale, load_episodes

INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
FAM = {"parametric": "#2a78d6", "Bayesian": "#eb6834", "model-free": "#1baf7a", "ML": "#6250d6"}
FAMILY = {"Shewhart": "parametric", "CUSUM": "parametric", "CUSUM-Poisson": "parametric",
          "GLR-CUSUM": "parametric", "MV-GLR (GMF)": "parametric", "NP-CUSUM (adaptive)": "model-free",
          "Binary-CUSUM": "model-free", "EWMA": "parametric", "Shiryaev-Roberts": "Bayesian",
          "NEWMA": "model-free", "Kernel-CUSUM": "model-free", "NUNC-Local": "model-free"}
plt.rcParams.update({"axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.titlecolor": INK, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF})


def fam(m):
    return "ML" if m.startswith("ML") else FAMILY.get(m, "parametric")


def frontier(c):
    """best #detected achievable at FA/hour <= x (monotone envelope of the sweep)."""
    c = c.sort_values("fa_per_hour")
    x = c.fa_per_hour.values; y = np.maximum.accumulate(c.n_detected.values)
    return x, y


def tradeoff_grid(folders, title, fname, xmax=3):
    paths = [os.path.join(RES, "real", f, "tradeoff_curves.csv") for f in folders]
    paths = [p for p in paths if os.path.exists(p)]
    if not paths:
        return
    cur = pd.concat([pd.read_csv(p) for p in paths])
    methods = list(dict.fromkeys(cur.method))
    n = len(methods); cols = 4; rows = int(np.ceil(n / cols))
    fig, axs = plt.subplots(rows, cols, figsize=(12, 2.4 * rows), sharex=True, sharey=True)
    ne = cur.n_episodes.max()
    for ax, m in zip(axs.flat, methods):
        for o in methods:
            x, y = frontier(cur[cur.method == o]); ax.step(x, y, where="post", color="#c9c8c2", lw=0.8)
        x, y = frontier(cur[cur.method == m]); ax.step(x, y, where="post", color=FAM[fam(m)], lw=2)
        ax.set_title(m, fontsize=9, loc="left"); ax.set_xlim(0, xmax); ax.set_ylim(0, ne + 0.5)
    for ax in axs.flat[n:]:
        ax.axis("off")
    fig.supxlabel("false alarms per hour (benign time, test days)", color=INK2)
    fig.supylabel(f"episodes detected (of {ne})", color=INK2)
    fig.suptitle(title, x=0.01, ha="left", color=INK, fontsize=11)
    used = sorted({fam(m) for m in methods}, key=list(FAM).index)
    handles = [plt.Line2D([], [], color=FAM[k], lw=2, label=k) for k in used]
    fig.legend(handles=handles, loc="upper right", ncol=4, frameon=False, fontsize=8)
    plt.tight_layout(); plt.savefig(os.path.join(RES, "figures", fname), dpi=140); plt.close()


def delay_heatmap(folder, title, fname, target=1.0, calib="oracle-test", extra=None):
    ps = [pd.read_csv(os.path.join(RES, "real", f, "per_episode.csv")) for f in [folder] + (extra or [])
          if os.path.exists(os.path.join(RES, "real", f, "per_episode.csv"))]
    if not ps:
        return
    p = pd.concat(ps)
    p = p[(p.target_fa == target) & (p.calib == calib)].copy()
    p["ep"] = p.day.str[:3] + " · " + p.label
    k = p.groupby(["method", "ep"]).cumcount()
    p["ep"] = np.where(k > 0, p["ep"] + " #" + (k + 1).astype(str), p["ep"])
    M = p.pivot_table(index="method", columns="ep", values="delay_s", aggfunc="first") / 60
    order_m = p.groupby("method").detected.sum().sort_values(ascending=False).index
    M = M.reindex(order_m)
    fig, ax = plt.subplots(figsize=(1.0 + 0.55 * M.shape[1], 0.9 + 0.33 * M.shape[0]))
    V = np.log10(1 + M.values)
    ax.imshow(V, cmap="Blues_r", vmin=0, vmax=np.log10(1 + 180), aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M.values[i, j]
            ax.text(j, i, "miss" if np.isnan(v) else f"{v:.0f}" if v >= 1 else f"{v*60:.0f}s",
                    ha="center", va="center", fontsize=6.5, color=INK2 if np.isnan(v) or v > 20 else "white")
    ax.set_xticks(range(M.shape[1])); ax.set_xticklabels(M.columns, rotation=60, ha="right", fontsize=7)
    ax.set_yticks(range(M.shape[0])); ax.set_yticklabels(M.index, fontsize=8); ax.grid(False)
    ax.set_title(title + "   (cell = delay in minutes; 'miss' = not detected)", loc="left", fontsize=10)
    plt.tight_layout(); plt.savefig(os.path.join(RES, "figures", fname), dpi=140); plt.close()


def example_paths(folder, day, methods, fname, scale="flow60"):
    f = os.path.join(RES, "real", folder, "store.pkl")
    if not os.path.exists(f):
        return
    st = pickle.load(open(f, "rb"))
    days, cfg = load_scale(scale); eps = load_episodes(scale, days)
    t = days[day]["time"]
    fig, axs = plt.subplots(len(methods) + 1, 1, figsize=(12, 1.5 * (len(methods) + 1)), sharex=True)
    axs[0].plot(t, days[day][cfg["feats"][0]], color=INK2, lw=0.7); axs[0].set_yscale("symlog")
    axs[0].set_ylabel(cfg["feats"][0], fontsize=8)
    for ax, m in zip(axs[1:], methods):
        S = st[m]["raw"][day]
        ax.plot(t, S, color=FAM[fam(m)], lw=0.9); ax.set_ylabel(m, fontsize=8)
        ax.set_yscale("symlog")
        for a in st[m].get("alarms_oracle_1", {}).get(day, []):
            ax.axvline(t.iloc[a], color="#e34948", lw=0.7, alpha=0.8)
    for ax in axs:
        for _, e in eps[(eps.day == day) & eps.main].iterrows():
            ax.axvspan(t.iloc[e.s], t.iloc[min(e.e, len(t) - 1)], color="#eda100", alpha=0.18, lw=0)
    for _, e in eps[(eps.day == day) & eps.main].iterrows():
        axs[0].text(t.iloc[e.s], axs[0].get_ylim()[1], e.label, fontsize=7, va="top", color=INK)
    axs[0].set_title(f"{day}: statistic paths (no-reset view), red lines = alarms at FA ≤ 1/h, amber = attacks",
                     loc="left", fontsize=10)
    plt.tight_layout(); plt.savefig(os.path.join(RES, "figures", fname), dpi=140); plt.close()


def synthetic_heatmap():
    f = os.path.join(RES, "synthetic", "synthetic_benchmark.csv")
    if not os.path.exists(f):
        return
    df = pd.read_csv(f)
    M = df.pivot(index="method", columns="scenario", values="CADD")
    R = M.div(M.min(axis=0), axis=1)  # relative to best method in each scenario
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.imshow(np.log2(R.values), cmap="Blues", vmin=0, vmax=4, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M.values[i, j]
            ax.text(j, i, "-" if np.isnan(v) else f"{v:.0f}", ha="center", va="center", fontsize=7.5,
                    color="white" if (not np.isnan(v) and R.values[i, j] > 4) else INK)
    ax.set_xticks(range(M.shape[1])); ax.set_xticklabels(M.columns, rotation=25, ha="right", fontsize=8)
    ax.set_yticks(range(M.shape[0])); ax.set_yticklabels(M.index, fontsize=8); ax.grid(False)
    ax.set_title("Synthetic: mean detection delay (samples) at matched ARL0 = 500; darker = slower vs best",
                 loc="left", fontsize=10)
    plt.tight_layout(); plt.savefig(os.path.join(RES, "figures", "synthetic_cadd_heatmap.png"), dpi=140); plt.close()


def runtime_bar():
    r = pd.read_csv(os.path.join(RES, "real", "flow60_static", "runtime.csv")).sort_values("us_per_sample")
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.barh(r.method, r.us_per_sample, color=[FAM[fam(m)] for m in r.method], height=0.6)
    ax.set_xscale("log"); ax.set_xlabel("µs per sample (13 channels, one CPU core)")
    for y, v in enumerate(r.us_per_sample):
        ax.text(v * 1.1, y, f"{v:.1f}", va="center", fontsize=7, color=INK2)
    ax.set_title("Compute cost per new observation", loc="left", fontsize=10)
    plt.tight_layout(); plt.savefig(os.path.join(RES, "figures", "runtime.png"), dpi=140); plt.close()


def scale_compare():
    """Thu+Fri episodes detected at FA <= 1/h, per method, for 60-s / 10-s / 1-s bins (best of static/adaptive)."""
    rows = []
    for scale, lab in [("flow60", "60 s (flows)"), ("pcap10", "10 s (packets)"), ("pcap1", "1 s (packets)")]:
        for var in ["static", "adaptive"]:
            p = os.path.join(RES, "real", f"{scale}_{var}", "per_episode.csv")
            if not os.path.exists(p):
                continue
            d = pd.read_csv(p)
            d = d[(d.calib == "oracle-test") & (d.target_fa == 1.0) & d.day.isin(["Thursday", "Friday"])]
            g = d.groupby("method").detected.mean().rename("rate").reset_index()
            g["scale"], g["variant"] = lab, var
            rows.append(g)
    if not rows:
        return
    df = pd.concat(rows)
    best = df.groupby(["method", "scale"]).rate.max().unstack()
    cols = [c for c in ["60 s (flows)", "10 s (packets)", "1 s (packets)"] if c in best]
    best = best[cols].sort_values(cols[0])
    fig, ax = plt.subplots(figsize=(8, 5))
    y = np.arange(len(best)); hgt = 0.8 / len(cols)
    shades = ["#2a78d6", "#7fb0ea", "#c9dcf5"]
    for i, c in enumerate(cols):
        ax.barh(y + i * hgt, best[c] * 100, height=hgt * 0.9, color=shades[i], label=c)
    ax.set_yticks(y + hgt); ax.set_yticklabels(best.index, fontsize=8)
    ax.set_xlabel("% of Thu+Fri attack episodes detected at FA ≤ 1/h (best of static/adaptive)")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("Which bin size? Detection at a fixed false-alarm budget", loc="left", fontsize=10)
    plt.tight_layout(); plt.savefig(os.path.join(RES, "figures", "scale_comparison.png"), dpi=140); plt.close()
    best.to_csv(os.path.join(RES, "figures", "scale_comparison.csv"))


if __name__ == "__main__":
    os.makedirs(os.path.join(RES, "figures"), exist_ok=True)
    tradeoff_grid(["flow60_static", "flow60_static_ml"], "60-s flow bins, static Monday model: detection vs false alarms",
                  "tradeoff_flow60_static.png")
    tradeoff_grid(["flow60_adaptive"], "60-s flow bins, adaptive baseline: detection vs false alarms",
                  "tradeoff_flow60_adaptive.png")
    for sc, lab in [("pcap10", "10-s"), ("pcap1", "1-s")]:
        for var, vl in [("static", "static Monday model"), ("adaptive", "adaptive baseline")]:
            tradeoff_grid([f"{sc}_{var}"], f"{lab} packet bins (Thu/Fri), {vl}", f"tradeoff_{sc}_{var}.png", xmax=6)
            delay_heatmap(f"{sc}_{var}", f"{lab} bins {var}, FA ≤ 1/h", f"delays_{sc}_{var}.png")
    delay_heatmap("flow60_static", "60-s bins, FA ≤ 1/h", "delays_flow60_static.png", extra=["flow60_static_ml"])
    delay_heatmap("flow60_adaptive", "60-s bins adaptive, FA ≤ 1/h", "delays_flow60_adaptive.png")
    example_paths("flow60_static", "Wednesday", ["CUSUM", "GLR-CUSUM", "NUNC-Local", "NEWMA", "Kernel-CUSUM"],
                  "paths_wednesday_flow60.png")
    scale_compare()
    synthetic_heatmap()
    runtime_bar()
    print("figures done")
