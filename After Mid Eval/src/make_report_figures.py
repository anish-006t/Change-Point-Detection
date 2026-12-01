"""Figures for the IEEE report -> report/figs/*.pdf (vector, single-column width).
fig_traffic.pdf  one test day of traffic: static vs adaptive input, attacks shaded
fig_acf.pdf      correlation between neighbouring bins: raw, AR-whitened, adaptive (normal traffic)
fig_tradeoff.pdf P_D vs measured false alarms per hour, 7 methods, 10 s and 60 s
fig_delay.pdf    share of attacks caught within t minutes, 7 methods, 10 s and 60 s
Usage: python src/make_report_figures.py
"""
import os, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from common import RES, load_scale, load_episodes, transform, adaptive_normalise, SCALES
from forecast import ARWhitener
from delay_analysis import matched

ROOT = os.path.dirname(RES)
OUT = os.path.join(ROOT, "report", "figs"); os.makedirs(OUT, exist_ok=True)
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
# validated categorical palette (dataviz reference, light mode), fixed order = step order
STEPS = [("CUSUM", "CUSUM", "static", "#257de0", "o", (0, (4, 2))),
         ("GLR-CUSUM", "GLR-CUSUM", "static", "#f47230", "s", (0, (4, 2))),
         ("AR-GLR-CUSUM", "AR-GLR-CUSUM", "static", "#00b894", "^", (0, (1, 1))),
         ("Shiryaev–Roberts", "Shiryaev-Roberts", "adaptive", "#f2a600", "D", "-"),
         ("EWMA", "EWMA", "adaptive", "#ee7fac", "v", "-"),
         ("NP-CUSUM", "NP-CUSUM (adaptive)", "adaptive", "#008a17", "P", "-"),
         ("LSTM + GLR-CUSUM", "LSTM-GLR-CUSUM", "adaptive", "#6a4ce2", "*", "-")]
INK, MUTED, GRID = "#222222", "#555555", "#dddddd"
plt.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 8,
                     "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 7, "xtick.labelsize": 7,
                     "ytick.labelsize": 7, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5, "lines.linewidth": 1.2,
                     "pdf.fonttype": 42})
W = 3.45  # IEEE single column (inches)
RUN = {("static", 10): "pcap10_static_lodo", ("static", 60): "pcap60_static_lodo",
       ("adaptive", 10): "pcap10_adaptive_lodo", ("adaptive", 60): "pcap60_adaptive_lodo"}


def fig_traffic(day="Wednesday"):
    days, cfg = load_scale("pcap10")
    X = {d: transform(df, cfg["feats"]) for d, df in days.items()}
    eps = load_episodes("pcap10", days)
    j = cfg["feats"].index("n_packets")
    allX = np.vstack([X[d] for d in DAYS])
    z_static = (X[day][:, j] - allX[:, j].mean()) / allX[:, j].std()
    Xa = adaptive_normalise(X, DAYS, cfg["sec"])
    z_adapt = Xa[day][:, j]
    t = days[day]["time"].dt.hour + days[day]["time"].dt.minute / 60 + days[day]["time"].dt.second / 3600
    fig, ax = plt.subplots(2, 1, figsize=(W, 2.9), sharex=True)
    for a, z, title in [(ax[0], z_static, "(a) Static input: one fixed normal level"),
                        (ax[1], np.clip(z_adapt, -10, 40), "(b) Adaptive input: compared with the last ~2 hours")]:
        for _, e in eps[(eps.day == day) & eps.main].iterrows():
            a.axvspan(t.iloc[e.s], t.iloc[min(e.e, len(t) - 1)], color="#f47230", alpha=0.18, lw=0)
        a.plot(t, z, color="#257de0", lw=0.6)
        a.set_title(title, loc="left", color=INK)
        a.set_ylabel("standardised\npacket count")
    ax[1].set_xlabel("time of day (hours), Wednesday, 10-second bins")
    ax[0].text(0.99, 0.95, "shaded = labelled attacks", transform=ax[0].transAxes, ha="right", va="top",
               fontsize=7, color=MUTED)
    fig.tight_layout(pad=0.3)
    fig.savefig(os.path.join(OUT, "fig_traffic.pdf")); plt.close(fig)


def acf(x, L):
    x = x - x.mean(); v = (x * x).sum()
    return np.array([(x[:-k] * x[k:]).sum() / v for k in range(1, L + 1)])


def fig_acf(L=30):
    days, cfg = load_scale("pcap10")
    X = {d: transform(df, cfg["feats"]) for d, df in days.items()}
    Xa = adaptive_normalise(X, DAYS, cfg["sec"])
    mon = X["Monday"]; half = len(mon) // 2
    ar = ARWhitener(p_max=30).fit(mon[:half])
    R = ar.transform(mon)[half:]
    curves = {"raw counts (static input)": mon[half:], "after AR whitening": R,
              "adaptive input": Xa["Monday"][half:]}
    fig, ax = plt.subplots(figsize=(W, 1.9))
    lags = np.arange(1, L + 1)
    for (lab, M), col, mk in zip(curves.items(), ["#257de0", "#00b894", "#f2a600"], ["o", "^", "D"]):
        A = np.array([acf(M[:, c], L) for c in range(M.shape[1]) if np.std(M[:, c]) > 0])
        ax.plot(lags, np.median(A, axis=0), color=col, marker=mk, ms=3, label=lab)
    ax.axhline(0, color=MUTED, lw=0.6)
    ax.set_xlabel("lag (number of 10-second bins)")
    ax.set_ylabel("median correlation\n(13 traffic counts)")
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout(pad=0.3)
    fig.savefig(os.path.join(OUT, "fig_acf.pdf")); plt.close(fig)


def fig_tradeoff():
    fig, axs = plt.subplots(1, 2, figsize=(W, 3.0), sharey=True)
    for ax, sec in zip(axs, (10, 60)):
        for lab, m, inp, col, mk, ls in STEPS:
            ops = pd.read_csv(os.path.join(RES, "cv", RUN[(inp, sec)], "operating_points.csv"))
            o = ops[(ops.method == m) & (ops.calib == "train-cal")].groupby("target_fa")[["fa_per_hour", "n_detected"]].mean()
            o = o.sort_values("fa_per_hour")
            lstm = m.startswith("LSTM")
            ax.plot(np.maximum(o.fa_per_hour, 0.03), o.n_detected / 20, color=col, marker=mk, ms=4 if lstm else 3,
                    lw=2.0 if lstm else 1.0, ls=ls, label=lab)
        ax.axvline(1.0, color=MUTED, lw=0.6, ls=":")
        ax.set_xscale("log"); ax.set_xlim(0.03, 10); ax.set_ylim(0, 1)
        ax.set_title(f"{sec}-second bins", color=INK)
        ax.set_xlabel("false alarms per hour")
    axs[0].set_ylabel("probability of detection")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 0.0), handlelength=2.4, columnspacing=1.2)
    fig.tight_layout(pad=0.3, rect=(0, 0.30, 1, 1))
    fig.savefig(os.path.join(OUT, "fig_tradeoff.pdf")); plt.close(fig)


def fig_delay(tmax=15):
    grid = np.linspace(0, tmax * 60, 181)
    fig, axs = plt.subplots(1, 2, figsize=(W, 3.0), sharey=True)
    for ax, sec in zip(axs, (10, 60)):
        for lab, m, inp, col, mk, ls in STEPS:
            run = RUN[(inp, sec)]
            ops = pd.read_csv(os.path.join(RES, "cv", run, "operating_points.csv")); ops = ops[ops.calib == "train-cal"]
            per = pd.read_csv(os.path.join(RES, "cv", run, "per_episode.csv"))
            e, fa = matched(ops, per, m)
            if e is None:
                continue
            dl = e.delay.dropna().values
            y = np.array([(dl <= t).sum() / 20 for t in grid])
            lstm = m.startswith("LSTM")
            ax.step(grid / 60, y, where="post", color=col, lw=2.0 if lstm else 1.0, ls=ls, label=lab)
        ax.axvline(5, color=MUTED, lw=0.6, ls=":")
        ax.set_xlim(0, tmax); ax.set_ylim(0, 1)
        ax.set_title(f"{sec}-second bins", color=INK)
        ax.set_xlabel("minutes after attack start")
    axs[0].set_ylabel("share of attacks detected")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 0.0), handlelength=2.4, columnspacing=1.2)
    fig.tight_layout(pad=0.3, rect=(0, 0.30, 1, 1))
    fig.savefig(os.path.join(OUT, "fig_delay.pdf")); plt.close(fig)


def fig_cusum_day(day="Friday", sec=10):
    """Plain CUSUM over one real test day, static vs adaptive input: same fold, fit and saved threshold as the
    experiments, restart after every alarm (as in the evaluation)."""
    from run_cv import prepare, make_folds, fold_parts, TWO_SIDED, DAY_ORDER
    from detectors import CusumGauss
    fig, axs = plt.subplots(2, 1, figsize=(W, 3.0), sharex=True)
    for ax, variant, title in [(axs[0], "static", "(a) Static"), (axs[1], "adaptive", "(b) Adaptive")]:
        days, cfg, eps, X = prepare(f"pcap{sec}", variant)
        order = [d for d in DAY_ORDER if d in X]
        train = [d for d in order if d != day]
        fit, cal, idx = fold_parts(train, X, eps, cfg)
        Xfit = np.vstack([x[m] for x, m in fit.values()])
        det = CusumGauss(1.0); det.two_sided = np.array([f in TWO_SIDED for f in cfg["feats"]]); det.fit(Xfit)
        thr = pd.read_csv(os.path.join(RES, "cv", f"pcap{sec}_{variant}_lodo", "thresholds.csv"))
        h = float(thr[(thr.method == "CUSUM") & (thr.test_day == day)]["h@1"].iloc[0])
        Xd = X[day]; T = len(Xd); path = np.full(T, np.nan); alarms = []; t = 0
        while t < T:
            S = det.statistic(Xd[t:]); hit = np.flatnonzero(S >= h)
            if not len(hit):
                path[t:] = S; break
            k = hit[0]; path[t:t + k + 1] = S[:k + 1]; alarms.append(t + k); t = t + k + 1
        tm = days[day]["time"]; hrs = (tm.dt.hour + tm.dt.minute / 60 + tm.dt.second / 3600).values
        E = eps[(eps.day == day) & eps.main]
        for _, e in E.iterrows():
            ax.axvspan(hrs[e.s], hrs[min(e.e, T - 1)], color="#f47230", alpha=0.18, lw=0)
        ax.plot(hrs, np.maximum(path, 1e-2), color="#257de0", lw=0.7)
        ax.axhline(h, color=INK, lw=0.8, ls="--")
        in_ep = np.zeros(T, bool)
        for _, e in E.iterrows():
            in_ep[max(0, e.s - cfg["pre_tol"]):min(T, e.e + cfg["grace"] + 1)] = True
        A = np.array(alarms, int)
        fa = int((~in_ep[A]).sum()) if len(A) else 0
        det_n = sum(1 for _, e in E.iterrows() if len(A) and ((A >= e.s - cfg["pre_tol"]) & (A <= e.e + cfg["grace"])).any())
        ax.set_yscale("log"); ax.set_ylim(1e-1, max(np.nanmax(path), h) * 3)
        ax.set_title(f"{title}: {det_n} of {len(E)} attacks found, {fa} false alarm{'s' if fa != 1 else ''}", loc="left", color=INK)
        ax.set_ylabel("CUSUM statistic")
        print(variant, "h=", h, "alarms", len(A), "FA", fa, "det", det_n)
    axs[0].text(0.99, 0.04, "dashed: threshold; shaded: attacks", transform=axs[0].transAxes,
                ha="right", va="bottom", fontsize=6.5, color=MUTED)
    axs[1].set_xlabel(f"time of day (hours), {day}, {sec}-second bins")
    fig.tight_layout(pad=0.3)
    fig.savefig(os.path.join(OUT, "fig_cusum_day.pdf")); plt.close(fig)




# ---------------------------------------------------------------- additional result figures
SHORT = {"CUSUM": "CUSUM", "GLR-CUSUM": "GLR", "AR-GLR-CUSUM": "AR-GLR", "Shiryaev–Roberts": "SR",
         "EWMA": "EWMA", "NP-CUSUM": "NP-CUSUM", "LSTM + GLR-CUSUM": "LSTM-GLR"}


def episode_table():
    ep = pd.read_csv(os.path.join(ROOT, "data", "episodes_60s.csv"), parse_dates=["start_time"])
    ep = ep[ep.attack_flows >= 10].sort_values("start_time")
    ep["key"] = ep.day + "|" + ep.label + "|" + ep.attack_flows.astype(str)
    return ep


def fig_attack_map(sec=10):
    """Rows = 20 attacks (time order), columns = 7 methods on their step input; cell = delay (min) or miss."""
    ep = episode_table()
    M = np.full((len(ep), len(STEPS)), np.nan)
    for j, (lab, m, inp, *_) in enumerate(STEPS):
        run = RUN[(inp, sec)]
        ops = pd.read_csv(os.path.join(RES, "cv", run, "operating_points.csv")); ops = ops[ops.calib == "train-cal"]
        per = pd.read_csv(os.path.join(RES, "cv", run, "per_episode.csv"))
        e, fa = matched(ops, per, m)
        if e is None:
            continue
        for i, k in enumerate(ep.key):
            if k in e.index and bool(e.loc[k, "det"]):
                M[i, j] = e.loc[k, "delay"] / 60
    day_ab = {"Tuesday": "Tue", "Wednesday": "Wed", "Thursday": "Thu", "Friday": "Fri"}
    nice = {"Web-Brute Force": "Web brute force", "Web-XSS": "XSS", "Web-Sql Injection": "SQL injection",
            "DoS Slowhttptest": "Slowhttptest", "DoS slowloris": "Slowloris", "DoS GoldenEye": "GoldenEye",
            "DoS Hulk": "DoS Hulk"}
    rows = [f"{day_ab[d]} {t:%H:%M} {nice.get(l, l)}" for d, t, l in zip(ep.day, ep.start_time, ep.label)]
    fig, ax = plt.subplots(figsize=(W, 4.3))
    cmap = matplotlib.colormaps["Blues_r"]
    norm = matplotlib.colors.Normalize(0, 15)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M[i, j]
            if np.isnan(v):
                ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor="#eeeeee", edgecolor="white", lw=1.5))
                ax.text(j + 0.5, i + 0.5, "–", ha="center", va="center", fontsize=6, color="#999999")
            else:
                c = cmap(norm(min(v, 15)) * 0.75)
                ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor=c, edgecolor="white", lw=1.5))
                ax.text(j + 0.5, i + 0.5, f"{v:.0f}" if v >= 1 else "<1", ha="center", va="center", fontsize=5.5,
                        color="white" if norm(min(v, 15)) * 0.75 < 0.45 else INK)
    ax.set_xlim(0, M.shape[1]); ax.set_ylim(M.shape[0], 0)
    ax.set_xticks(np.arange(M.shape[1]) + 0.5)
    ax.set_xticklabels([SHORT[s[0]] for s in STEPS], rotation=40, ha="right", fontsize=6.5)
    ax.set_yticks(np.arange(M.shape[0]) + 0.5); ax.set_yticklabels(rows, fontsize=6)
    ax.tick_params(length=0); ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    n_det = (~np.isnan(M)).sum(axis=0)
    for j, n in enumerate(n_det):
        ax.text(j + 0.5, -0.4, f"{n}/20", ha="center", va="bottom", fontsize=6, color=MUTED)
    fig.tight_layout(pad=0.3)
    fig.savefig(os.path.join(OUT, "fig_attack_map.pdf"), bbox_inches="tight", pad_inches=0.02); plt.close(fig)
    return M, rows


def fig_binsize():
    runs = {1: "pcap1_static_lodo", 10: "pcap10_static_lodo", 60: "pcap60_static_lodo"}
    fig, ax = plt.subplots(figsize=(W, 2.3))
    xs = np.array([0, 1, 2])
    for lab, m, inp, col, mk, ls in STEPS:
        ys = []
        for s in (1, 10, 60):
            T = pd.read_csv(os.path.join(RES, "cv", runs[s], "summary_table.csv")).set_index("method")
            v = T.loc[m, "_eq1"] if m in T.index else -1
            ys.append(v / 20 if v >= 0 else np.nan)
        lstm = m.startswith("LSTM")
        ax.plot(xs, ys, color=col, marker=mk, ms=4 if lstm else 3, lw=2.0 if lstm else 1.0, ls=ls, label=lab)
    ax.set_xticks(xs); ax.set_xticklabels(["1 s", "10 s", "60 s"]); ax.set_xlim(-0.2, 2.2); ax.set_ylim(0, 1)
    ax.set_xlabel("bin size (static input, day-wise split)"); ax.set_ylabel("probability of detection\nat 1 false alarm/h")
    ax.legend(frameon=False, ncol=2, fontsize=6.5, loc="upper left", handlelength=2.2)
    fig.tight_layout(pad=0.3)
    fig.savefig(os.path.join(OUT, "fig_binsize.pdf"), bbox_inches="tight", pad_inches=0.02); plt.close(fig)


def fig_forward():
    a = pd.read_csv(os.path.join(RES, "cv", "pcap10_static_lodo", "summary_table.csv")).set_index("method")
    b = pd.read_csv(os.path.join(RES, "cv", "pcap10_static_forward", "summary_table.csv")).set_index("method")
    fig, ax = plt.subplots(figsize=(W, 2.2))
    for i, (lab, m, inp, col, mk, ls) in enumerate(STEPS):
        y = len(STEPS) - 1 - i
        va, vb = a.loc[m, "_eq1"] / 20, b.loc[m, "_eq1"] / 20
        ax.plot([va, vb], [y, y], color=GRID, lw=2.5, zorder=1)
        ax.scatter([va], [y], color="#257de0", marker="o", s=22, zorder=3, label="day-wise split" if i == 0 else None)
        ax.scatter([vb], [y], color="#f47230", marker="s", s=22, zorder=3, label="forward in time" if i == 0 else None)
    ax.set_yticks(range(len(STEPS))); ax.set_yticklabels([s[0] for s in STEPS][::-1], fontsize=6.5)
    ax.set_xlim(0, 1); ax.set_xlabel("probability of detection at 1 false alarm/h")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=2, fontsize=6.5)
    fig.tight_layout(pad=0.3)
    fig.savefig(os.path.join(OUT, "fig_forward.pdf"), bbox_inches="tight", pad_inches=0.02); plt.close(fig)


if __name__ == "__main__":
    fig_cusum_day(); fig_acf(); fig_tradeoff(); fig_delay()
    M, rows = fig_attack_map(); fig_binsize(); fig_forward()
    print("figures written to", OUT)
