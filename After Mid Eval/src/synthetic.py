"""P5: synthetic benchmark of every detector at matched ARL0.

For each scenario:
  * reference (benign) sample of 2000 points -> det.fit
  * ARL0: one long null stream, surveillance with reset -> ARL0 = T / #alarms; bisection on h to hit
    the target ARL0 (default 500)
  * CADD: M streams with change at gamma = 150; delay = first alarm - gamma among runs with no
    alarm before gamma (Pollak-style conditional delay); also miss rate within 600 samples
"""
import os, sys, time
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
sys.path.insert(0, os.path.dirname(__file__))
from detectors import default_detectors
from common import alarms_with_reset, RES

GAMMA, POST, M, NULL_T, ARL0 = 150, 600, 150, 60000, 500
RNG = np.random.default_rng


def ar1(rng, n, d, rho):
    e = rng.normal(size=(n, d)) * np.sqrt(1 - rho ** 2)
    x = np.zeros((n, d)); x[0] = rng.normal(size=d)
    for t in range(1, n):
        x[t] = rho * x[t - 1] + e[t]
    return x


def bimodal(rng, n, d):  # mean 0, var 1, very non-Gaussian
    return rng.choice([-0.9, 0.9], size=(n, d)) + rng.normal(0, np.sqrt(1 - 0.81), size=(n, d))


SCEN = {
    # name: (null generator, post-change generator)
    "mean +1.0": (lambda r, n: r.normal(size=(n, 1)), lambda r, n: r.normal(1.0, 1, size=(n, 1))),
    "mean +0.5": (lambda r, n: r.normal(size=(n, 1)), lambda r, n: r.normal(0.5, 1, size=(n, 1))),
    "variance x2 (sd 1->2)": (lambda r, n: r.normal(size=(n, 1)), lambda r, n: r.normal(0, 2, size=(n, 1))),
    "shape (Gauss->bimodal, same mean/var)": (lambda r, n: r.normal(size=(n, 1)), (lambda r, n: bimodal(r, n, 1))),
    "Poisson 20->26 (log1p)": (lambda r, n: np.log1p(r.poisson(20, size=(n, 1))), lambda r, n: np.log1p(r.poisson(26, size=(n, 1)))),
    "AR(1) rho=0.7, mean +1": (lambda r, n: ar1(r, n, 1, 0.7), lambda r, n: ar1(r, n, 1, 0.7) + 1.0),
    "ramp 0->2 over 200": (lambda r, n: r.normal(size=(n, 1)), lambda r, n: r.normal(size=(n, 1)) + np.minimum(np.arange(n) / 200 * 2, 2)[:, None]),
    "5-dim, shift +1 in 1 channel": (lambda r, n: r.normal(size=(n, 5)), lambda r, n: r.normal(size=(n, 5)) + np.r_[1.0, 0, 0, 0, 0]),
}


def make_det(i):
    d = default_detectors("minute")
    for x in d:
        x.two_sided = None
    return d[i]


def run_one(scen, i):
    gen0, gen1 = SCEN[scen]
    rng = RNG(sum(map(ord, scen)) * 7919 + i)
    det = make_det(i)
    if det.name == "CUSUM-Poisson" and not scen.startswith("Poisson"):
        return None
    ref = gen0(rng, 2000)
    det.fit(ref)
    null = gen0(rng, NULL_T)
    S = det.statistic(null)
    t0 = time.perf_counter(); det.statistic(null[:5000]); us = (time.perf_counter() - t0) / 5000 * 1e6
    pos = S[S > 0]
    lo, hi = np.log(np.quantile(pos, 0.3) / 50 + 1e-9), np.log(S.max() * 3 + 1e-9)
    for _ in range(22):  # bisection on log h for ARL0
        h = np.exp((lo + hi) / 2)
        a = alarms_with_reset(det, null, h, max_alarms=NULL_T // 50)
        arl = NULL_T / (len(a) + 1) if a is not None else 1.0
        if arl < ARL0:
            lo = np.log(h)
        else:
            hi = np.log(h)
    h = np.exp(hi)
    a = alarms_with_reset(det, null, h)
    arl = NULL_T / max(len(a), 1)
    delays, early, miss = [], 0, 0
    for m in range(M):
        x = np.vstack([gen0(rng, GAMMA), gen1(rng, POST)])
        S = det.statistic(x)
        hit = np.flatnonzero(S >= h)
        if len(hit) and hit[0] < GAMMA:
            early += 1; continue
        if not len(hit):
            miss += 1; continue
        delays.append(hit[0] - GAMMA)
    return dict(scenario=scen, method=det.name, h=h, ARL0=arl, CADD=np.mean(delays) if delays else np.nan,
                median_delay=np.median(delays) if delays else np.nan, miss_rate=miss / max(M - early, 1),
                early_alarm_frac=early / M, us_per_sample=us)


def main():
    n_det = len(default_detectors("minute"))
    jobs = [(s, i) for s in SCEN for i in range(n_det)]
    res = Parallel(n_jobs=10, verbose=5)(delayed(run_one)(s, i) for s, i in jobs)
    df = pd.DataFrame([r for r in res if r])
    out = os.path.join(RES, "synthetic"); os.makedirs(out, exist_ok=True)
    df.to_csv(os.path.join(out, "synthetic_benchmark.csv"), index=False)
    piv = df.pivot(index="method", columns="scenario", values="CADD")
    piv.to_csv(os.path.join(out, "synthetic_CADD_table.csv"))
    print(df.pivot(index="method", columns="scenario", values="ARL0").round(0).to_string())
    print(piv.round(1).to_string())
    print(df.pivot(index="method", columns="scenario", values="miss_rate").round(2).to_string())


if __name__ == "__main__":
    main()
