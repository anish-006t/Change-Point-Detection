"""P3: Is the benign pre-change model (f0) Poisson / Gaussian / IID / stationary?"""
import os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from common import load_scale, load_episodes, RES, transform

def acf(x, lags=30):
    x = x - x.mean()
    v = (x * x).mean()
    return np.array([(x[:-k] * x[k:]).mean() / v for k in range(1, lags + 1)])

def main(scale):
    out = os.path.join(RES, "eda", scale); os.makedirs(out, exist_ok=True)
    days, cfg = load_scale(scale)
    eps = load_episodes(scale, days)
    feats = cfg["feats"]
    mon = days["Monday"]
    rows = []
    for f in feats:
        x = mon[f].values.astype(float)
        lx = transform(mon, [f])[:, 0]
        a = acf(lx, 10)
        rows.append(dict(feature=f, mean=x.mean(), var=x.var(), dispersion=x.var() / max(x.mean(), 1e-9),
                         skew_raw=pd.Series(x).skew(), skew_log=pd.Series(lx).skew(),
                         acf1=a[0], acf5=a[4], acf10=a[9]))
    tab = pd.DataFrame(rows)
    tab.to_csv(os.path.join(out, "monday_benign_stats.csv"), index=False)
    print(tab.round(3).to_string())

    # day-wise benign drift of the main volume channel
    key = feats[0]
    drift = []
    for d, df in days.items():
        m = np.ones(len(df), bool)
        for _, e in eps[eps.day == d].iterrows():
            m[max(0, e.s - 5):e.e + 6] = False
        v = np.log1p(df[key].values[m])
        drift.append(dict(day=d, mean_log=v.mean(), sd_log=v.std(), hours=m.sum() * cfg["sec"] / 3600))
    print(pd.DataFrame(drift).round(3).to_string())
    pd.DataFrame(drift).to_csv(os.path.join(out, "benign_drift_by_day.csv"), index=False)

    # Figures: streams with attack shading
    fig, axs = plt.subplots(len(days), 1, figsize=(13, 2.3 * len(days)), sharex=False)
    for ax, (d, df) in zip(axs, days.items()):
        ax.plot(df["time"], df[key], lw=0.6, color="#33658a")
        ax.set_yscale("symlog")
        for _, e in eps[(eps.day == d) & eps.main].iterrows():
            ax.axvspan(df["time"].iloc[e.s], df["time"].iloc[min(e.e, len(df) - 1)], color="#f6ae2d", alpha=0.35)
            ax.text(df["time"].iloc[e.s], ax.get_ylim()[1] * 0.5, e.label, fontsize=7, rotation=90, va="top")
        ax.set_ylabel(f"{d}\n{key}", fontsize=8)
    plt.tight_layout(); plt.savefig(os.path.join(out, "streams_with_attacks.png"), dpi=130); plt.close()

    # Poisson check + ACF
    fig, axs = plt.subplots(1, 3, figsize=(14, 3.5))
    x = mon[key].values.astype(float)
    axs[0].hist(x, bins=60, density=True, alpha=0.6, label="Monday benign")
    from scipy.stats import poisson, norm
    k = np.arange(int(x.min()), int(np.percentile(x, 99.5)))
    axs[0].plot(k, poisson.pmf(k, x.mean()), "r-", lw=1, label=f"Poisson(λ={x.mean():.0f})")
    axs[0].set_xlim(0, np.percentile(x, 99.5)); axs[0].legend(fontsize=8); axs[0].set_title(f"{key}: var/mean = {x.var()/x.mean():.0f}")
    lx = np.log1p(x)
    axs[1].hist(lx, bins=60, density=True, alpha=0.6)
    g = np.linspace(lx.min(), lx.max(), 200); axs[1].plot(g, norm.pdf(g, lx.mean(), lx.std()), "r-")
    axs[1].set_title("log1p: Gaussian fit")
    for f in feats[:6]:
        axs[2].plot(range(1, 31), acf(transform(mon, [f])[:, 0], 30), label=f, lw=1)
    axs[2].axhline(0, color="k", lw=0.5); axs[2].legend(fontsize=7); axs[2].set_title("Autocorrelation (Monday)")
    axs[2].set_xlabel("lag (bins)")
    plt.tight_layout(); plt.savefig(os.path.join(out, "f0_model_check.png"), dpi=130); plt.close()

if __name__ == "__main__":
    for s in sys.argv[1:] or ["flow60"]:
        print("=====", s); main(s)
