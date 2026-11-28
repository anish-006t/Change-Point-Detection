"""N2 diagnostics: does AR prewhitening make benign traffic white?

For each scale and normalisation variant:
  * fit ARWhitener on the Monday reference part (same split as run_real.prepare)
  * report per-channel AR order, persistence sum(a_i), innovation sd
  * lag-1..lag-5 autocorrelation and Ljung-Box p-value (lag 10) of the features before and after
    whitening, on held-out Monday and on the benign bins of every test day
  * the predicted information loss for a level shift, (1 - sum a)^2 / sigma_e^2, relative to IID
Outputs: results/ar/<scale>_<variant>_orders.csv, _whiteness.csv
Usage:   python src/ar_diagnostics.py flow60 pcap10 pcap1
"""
import os, sys
import numpy as np
import pandas as pd
from statsmodels.stats.diagnostic import acorr_ljungbox
sys.path.insert(0, os.path.dirname(__file__))
from common import RES
from run_real import prepare
from forecast import ARWhitener

P_MAX = {60: 5, 10: 30, 1: 60}


def acf(v, k):
    v = v - v.mean()
    den = (v * v).sum()
    return float((v[:-k] * v[k:]).sum() / den) if den > 0 else np.nan


def benign_mask(n, E, cfg):
    m = np.ones(n, bool)
    for _, e in E.iterrows():
        m[max(0, e.s - cfg["pre_tol"]):min(n, e.e + cfg["grace"] + 1)] = False
    return m


def run(scale, variant):
    days, cfg, eps, X, Xfit, Xcal = prepare(scale, variant)
    feats = cfg["feats"]
    wh = ARWhitener(p_max=P_MAX[cfg["sec"]]).fit(Xfit)
    orders = pd.DataFrame(wh.summary(feats))
    orders["info_ratio_vs_iid"] = (1 - orders.sum_a) ** 2 / orders.sigma_e ** 2
    rows = []
    sets = {"Monday-heldout": Xcal}
    for d in cfg["test_days"]:
        sets[d] = X[d][benign_mask(len(X[d]), eps[eps.day == d], cfg)]
    for name, Xs in sets.items():
        Zraw = (Xs - wh.mu) / wh.sd
        R = wh.transform(Xs)
        for j, f in enumerate(feats):
            for kind, v in (("raw", Zraw[:, j]), ("AR-resid", R[:, j])):
                if np.std(v) < 1e-9:
                    continue
                lb = acorr_ljungbox(v, lags=[10], return_df=True)
                rows.append(dict(set=name, channel=f, kind=kind, sd=float(np.std(v)),
                                 **{f"acf{k}": acf(v, k) for k in (1, 2, 5)},
                                 lb_stat=float(lb.lb_stat.iloc[0]), lb_p=float(lb.lb_pvalue.iloc[0])))
    W = pd.DataFrame(rows)
    out = os.path.join(RES, "ar"); os.makedirs(out, exist_ok=True)
    orders.to_csv(os.path.join(out, f"{scale}_{variant}_orders.csv"), index=False)
    W.to_csv(os.path.join(out, f"{scale}_{variant}_whiteness.csv"), index=False)
    piv = W.groupby(["set", "kind"])[["acf1", "acf5", "sd"]].median().unstack("kind").round(3)
    print(f"\n=== {scale} {variant}: AR orders {dict(zip(feats, wh.order))}")
    print("median sum(a) =", round(float(np.median(wh.persistence)), 3),
          " median info ratio vs IID =", round(float(orders.info_ratio_vs_iid.median()), 3))
    print(piv.to_string())


if __name__ == "__main__":
    for s in sys.argv[1:] or ["flow60"]:
        for v in ("static", "adaptive"):
            run(s, v)
